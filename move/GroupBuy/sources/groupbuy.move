module groupbuy::groupbuy {
    use std::signer;
    use std::error;
    use aptos_framework::timestamp;
    use aptos_framework::coin;
    use aptos_framework::account;
    use aptos_std::type_info;

    /// Error codes
    const E_NOT_VENDOR: u64 = 1;
    const E_DEAL_NOT_FOUND: u64 = 2;
    const E_DEAL_EXPIRED: u64 = 3;
    const E_DEAL_NOT_ACTIVE: u64 = 4;
    const E_THRESHOLD_NOT_MET: u64 = 5;
    const E_ALREADY_COMMITTED: u64 = 6;
    const E_INSUFFICIENT_FUNDS: u64 = 7;
    const E_ALREADY_SETTLED: u64 = 8;
    const E_INVALID_AMOUNT: u64 = 9;

    /// Deal status
    const STATUS_ACTIVE: u8 = 1;
    const STATUS_THRESHOLD_MET: u8 = 2;
    const STATUS_SETTLED: u8 = 3;
    const STATUS_EXPIRED: u8 = 4;
    const STATUS_CANCELLED: u8 = 5;

    /// Deal struct
    struct Deal has store {
        id: u64,
        vendor: address,
        product_name: vector<u8>,
        original_price: u64,
        discounted_price: u64,
        threshold: u64,
        current_count: u64,
        status: u8,
        expires_at: u64,
        created_at: u64,
        settlement_tx_hash: vector<u8>,
    }

    /// User commitment struct
    struct UserCommitment has store {
        deal_id: u64,
        user: address,
        amount: u64,
        committed_at: u64,
        settled: bool,
    }

    /// Store struct for vendor
    struct VendorStore has key {
        deals: vector<Deal>,
        next_deal_id: u64,
    }

    /// Store struct for user commitments
    struct UserCommitments has key {
        commitments: vector<UserCommitment>,
    }

    /// Initialize module
    public entry fun initialize(account: &signer) {
        let vendor_addr = signer::address_of(account);
        if (!exists<VendorStore>(vendor_addr)) {
            move_to(account, VendorStore {
                deals: vector::empty(),
                next_deal_id: 1,
            });
        }
    }

    /// Create a new deal
    public entry fun create_deal(
        vendor: &signer,
        product_name: vector<u8>,
        original_price: u64,
        discounted_price: u64,
        threshold: u64,
        expires_in_seconds: u64,
    ) acquires VendorStore {
        let vendor_addr = signer::address_of(vendor);
        
        if (!exists<VendorStore>(vendor_addr)) {
            initialize(vendor);
        };
        
        let store = borrow_global_mut<VendorStore>(vendor_addr);
        let current_time = timestamp::now_seconds();
        
        let new_deal = Deal {
            id: store.next_deal_id,
            vendor: vendor_addr,
            product_name,
            original_price,
            discounted_price,
            threshold,
            current_count: 0,
            status: STATUS_ACTIVE,
            expires_at: current_time + expires_in_seconds,
            created_at: current_time,
            settlement_tx_hash: vector::empty(),
        };
        
        vector::push_back(&mut store.deals, new_deal);
        store.next_deal_id = store.next_deal_id + 1;
    }

    /// User commits to a deal
    public entry fun user_commit(
        user: &signer,
        deal_id: u64,
        vendor_address: address,
    ) acquires VendorStore, UserCommitments {
        let user_addr = signer::address_of(user);
        let current_time = timestamp::now_seconds();
        
        // Get deal
        let store = borrow_global_mut<VendorStore>(vendor_address);
        let deal = get_deal_mut(&mut store.deals, deal_id);
        
        // Validate deal
        assert!(deal.status == STATUS_ACTIVE, error::invalid_state(E_DEAL_NOT_ACTIVE));
        assert!(current_time < deal.expires_at, error::invalid_state(E_DEAL_EXPIRED));
        
        // Check if user already committed
        if (exists<UserCommitments>(user_addr)) {
            let commitments = borrow_global_mut<UserCommitments>(user_addr);
            let idx = 0;
            let len = vector::length(&commitments.commitments);
            while (idx < len) {
                let commitment = vector::borrow(&commitments.commitments, idx);
                if (commitment.deal_id == deal_id && !commitment.settled) {
                    abort error::already_exists(E_ALREADY_COMMITTED)
                };
                idx = idx + 1;
            };
        };
        
        // Create commitment
        if (!exists<UserCommitments>(user_addr)) {
            move_to(user, UserCommitments {
                commitments: vector::empty(),
            });
        };
        
        let commitments = borrow_global_mut<UserCommitments>(user_addr);
        let commitment = UserCommitment {
            deal_id,
            user: user_addr,
            amount: deal.discounted_price,
            committed_at: current_time,
            settled: false,
        };
        vector::push_back(&mut commitments.commitments, commitment);
        
        // Update deal
        deal.current_count = deal.current_count + 1;
        if (deal.current_count >= deal.threshold) {
            deal.status = STATUS_THRESHOLD_MET;
        };
    }

    /// Settle a deal (called when threshold is met)
    public entry fun settle_deal(
        vendor: &signer,
        deal_id: u64,
    ) acquires VendorStore {
        let vendor_addr = signer::address_of(vendor);
        let store = borrow_global_mut<VendorStore>(vendor_addr);
        let deal = get_deal_mut(&mut store.deals, deal_id);
        
        // Validate
        assert!(deal.vendor == vendor_addr, error::permission_denied(E_NOT_VENDOR));
        assert!(deal.status == STATUS_THRESHOLD_MET || deal.status == STATUS_ACTIVE, error::invalid_state(E_DEAL_NOT_ACTIVE));
        assert!(deal.current_count >= deal.threshold, error::invalid_state(E_THRESHOLD_NOT_MET));
        assert!(deal.status != STATUS_SETTLED, error::invalid_state(E_ALREADY_SETTLED));
        
        // Mark as settled
        deal.status = STATUS_SETTLED;
        // In production, settlement_tx_hash would be set from transaction metadata
    }

    /// Get deal status
    public fun get_deal_status(
        vendor_address: address,
        deal_id: u64,
    ): (u8, u64, u64, u64) acquires VendorStore {
        if (!exists<VendorStore>(vendor_address)) {
            return (0, 0, 0, 0)
        };
        
        let store = borrow_global<VendorStore>(vendor_address);
        let deal = get_deal(&store.deals, deal_id);
        
        if (deal.id == 0) {
            return (0, 0, 0, 0)
        };
        
        (deal.status, deal.current_count, deal.threshold, deal.expires_at)
    }

    /// Get user commitment status
    public fun get_user_commitment(
        user_address: address,
        deal_id: u64,
    ): (bool, u64) acquires UserCommitments {
        if (!exists<UserCommitments>(user_address)) {
            return (false, 0)
        };
        
        let commitments = borrow_global<UserCommitments>(user_address);
        let idx = 0;
        let len = vector::length(&commitments.commitments);
        
        while (idx < len) {
            let commitment = vector::borrow(&commitments.commitments, idx);
            if (commitment.deal_id == deal_id) {
                return (true, commitment.amount)
            };
            idx = idx + 1;
        };
        
        (false, 0)
    }

    /// Helper function to get deal (mutable)
    fun get_deal_mut(deals: &mut vector<Deal>, deal_id: u64): &mut Deal {
        let idx = 0;
        let len = vector::length(deals);
        
        while (idx < len) {
            let deal = vector::borrow_mut(deals, idx);
            if (deal.id == deal_id) {
                return deal
            };
            idx = idx + 1;
        };
        
        abort error::not_found(E_DEAL_NOT_FOUND)
    }

    /// Helper function to get deal (immutable)
    fun get_deal(deals: &vector<Deal>, deal_id: u64): Deal {
        let idx = 0;
        let len = vector::length(deals);
        
        while (idx < len) {
            let deal = vector::borrow(deals, idx);
            if (deal.id == deal_id) {
                return *deal
            };
            idx = idx + 1;
        };
        
        Deal {
            id: 0,
            vendor: @0x0,
            product_name: vector::empty(),
            original_price: 0,
            discounted_price: 0,
            threshold: 0,
            current_count: 0,
            status: 0,
            expires_at: 0,
            created_at: 0,
            settlement_tx_hash: vector::empty(),
        }
    }
}

