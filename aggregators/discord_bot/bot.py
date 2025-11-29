"""
Discord Bot for GroupBuy - Monitors Discord for buying intent
"""

import discord
from discord.ext import commands
import asyncio
import logging
from typing import Optional
from aggregators.config import config
from aggregators.shared.groupbuy_client import GroupBuyClient

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class GroupBuyBot(commands.Bot):
    """Discord bot for GroupBuy platform"""
    
    def __init__(self):
        intents = discord.Intents.default()
        intents.message_content = True
        intents.members = True
        
        super().__init__(
            command_prefix=config.DISCORD_COMMAND_PREFIX,
            intents=intents,
            help_command=None
        )
        
        self.groupbuy_client = None
    
    async def setup_hook(self):
        """Called when bot is starting"""
        logger.info("Setting up GroupBuy Discord Bot...")
        self.groupbuy_client = GroupBuyClient()
        await self.groupbuy_client.__aenter__()
        
        # Check backend health
        is_healthy = await self.groupbuy_client.health_check()
        if not is_healthy:
            logger.warning("GroupBuy backend is not reachable!")
        else:
            logger.info("Connected to GroupBuy backend")
    
    async def close(self):
        """Called when bot is shutting down"""
        if self.groupbuy_client:
            await self.groupbuy_client.__aexit__(None, None, None)
        await super().close()
    
    async def on_ready(self):
        """Called when bot is ready"""
        logger.info(f'{self.user} has connected to Discord!')
        logger.info(f'Bot is in {len(self.guilds)} guilds')
        
        # Set bot status
        await self.change_presence(
            activity=discord.Activity(
                type=discord.ActivityType.watching,
                name="for group buying opportunities 🛒"
            )
        )
    
    async def on_message(self, message):
        """Called when a message is sent"""
        # Ignore bot messages
        if message.author.bot:
            return
        
        # Process commands first
        await self.process_commands(message)
        
        # Then check for buying intent keywords
        await self.check_buying_intent(message)
    
    async def check_buying_intent(self, message):
        """
        Check message for buying intent keywords and respond with deals
        """
        content = message.content.lower()
        
        # Check for keywords
        keywords = config.BUYING_INTENT_KEYWORDS
        found_keyword = None
        
        for keyword in keywords:
            if keyword in content:
                found_keyword = keyword
                break
        
        if not found_keyword:
            return
        
        # Extract product name
        from aggregators.shared.groupbuy_client import extract_product_name
        product_name = extract_product_name(message.content)
        
        if not product_name:
            # Try to use context from message
            product_name = message.content[:50]  # Use first 50 chars as fallback
        
        # Search for matching deals
        async with GroupBuyClient() as client:
            deals = await client.search_deals(product_name)
            
            if deals:
                # Find best deal
                best_deal = max(
                    deals,
                    key=lambda d: (
                        (d.get('original_price', 0) - d.get('discounted_price', 0)) / 
                        max(d.get('original_price', 1), 1)
                    )
                )
                
                discount = (
                    (best_deal.get('original_price', 0) - best_deal.get('discounted_price', 0)) / 
                    max(best_deal.get('original_price', 1), 1) * 100
                )
                
                # Create embed response
                embed = discord.Embed(
                    title="🛒 GroupBuy Deal Found!",
                    description=f"Found a deal for **{product_name}**",
                    color=discord.Color.green()
                )
                
                embed.add_field(
                    name="Product",
                    value=best_deal.get('product_name', 'N/A'),
                    inline=False
                )
                
                embed.add_field(
                    name="Discount",
                    value=f"{discount:.0f}% OFF",
                    inline=True
                )
                
                embed.add_field(
                    name="Price",
                    value=f"${best_deal.get('discounted_price', 0):.2f}",
                    inline=True
                )
                
                embed.add_field(
                    name="Progress",
                    value=f"{best_deal.get('current_count', 0)}/{best_deal.get('threshold', 0)} people",
                    inline=True
                )
                
                embed.add_field(
                    name="Join Deal",
                    value=f"[Click here](http://localhost:8000/dashboard?deal={best_deal.get('id')})",
                    inline=False
                )
                
                embed.set_footer(text="GroupBuy - AI-Powered Group Buying")
                
                await message.reply(embed=embed)
                
                logger.info(f"Responded to buying intent in {message.channel.name}")


# Bot instance
bot = GroupBuyBot()


@bot.command(name='deals', help='Show all active GroupBuy deals')
async def show_deals(ctx):
    """Show all active deals"""
    async with GroupBuyClient() as client:
        deals = await client.get_all_deals()
        
        if not deals:
            await ctx.send("No active deals at the moment. Check back later! 🛒")
            return
        
        # Limit to 10 deals for Discord message limits
        deals = deals[:10]
        
        embed = discord.Embed(
            title="🛒 Active GroupBuy Deals",
            description=f"Found {len(deals)} active deal(s)",
            color=discord.Color.blue()
        )
        
        for deal in deals:
            discount = (
                (deal.get('original_price', 0) - deal.get('discounted_price', 0)) / 
                max(deal.get('original_price', 1), 1) * 100
            )
            
            embed.add_field(
                name=f"{deal.get('product_name', 'Unknown')} - {discount:.0f}% OFF",
                value=f"${deal.get('discounted_price', 0):.2f} | {deal.get('current_count', 0)}/{deal.get('threshold', 0)} people | [Join](http://localhost:8000/dashboard?deal={deal.get('id')})",
                inline=False
            )
        
        embed.set_footer(text="Use !search <product> to find specific deals")
        
        await ctx.send(embed=embed)


@bot.command(name='search', help='Search for deals on a product')
async def search_deals(ctx, *, product_name: str = None):
    """Search for deals matching a product"""
    if not product_name:
        await ctx.send("Usage: `!search <product name>`\nExample: `!search iPhone 15`")
        return
    
    async with GroupBuyClient() as client:
        deals = await client.search_deals(product_name)
        
        if not deals:
            await ctx.send(f"No deals found for **{product_name}**. Try `!deals` to see all active deals.")
            return
        
        # Show best deal
        best_deal = max(
            deals,
            key=lambda d: (
                (d.get('original_price', 0) - d.get('discounted_price', 0)) / 
                max(d.get('original_price', 1), 1)
            )
        )
        
        discount = (
            (best_deal.get('original_price', 0) - best_deal.get('discounted_price', 0)) / 
            max(best_deal.get('original_price', 1), 1) * 100
        )
        
        embed = discord.Embed(
            title=f"🔍 Deal Search: {product_name}",
            color=discord.Color.green()
        )
        
        embed.add_field(
            name="Product",
            value=best_deal.get('product_name', 'N/A'),
            inline=False
        )
        
        embed.add_field(
            name="Discount",
            value=f"{discount:.0f}% OFF",
            inline=True
        )
        
        embed.add_field(
            name="Price",
            value=f"${best_deal.get('discounted_price', 0):.2f}",
            inline=True
        )
        
        embed.add_field(
            name="Progress",
            value=f"{best_deal.get('current_count', 0)}/{best_deal.get('threshold', 0)} people",
            inline=True
        )
        
        embed.add_field(
            name="Join Deal",
            value=f"[Click here](http://localhost:8000/dashboard?deal={best_deal.get('id')})",
            inline=False
        )
        
        if len(deals) > 1:
            embed.set_footer(text=f"Found {len(deals)} matching deals. Showing best one.")
        
        await ctx.send(embed=embed)


@bot.command(name='join', help='Join a specific deal by ID')
async def join_deal(ctx, deal_id: str = None):
    """Join a deal by ID"""
    if not deal_id:
        await ctx.send("Usage: `!join <deal_id>`\nGet deal ID from `!deals` command")
        return
    
    # Create intent for user
    user_address = f"discord:{ctx.author.id}"  # Use Discord ID as address
    
    async with GroupBuyClient() as client:
        intent = await client.create_intent(
            deal_id=deal_id,
            user_address=user_address,
            source="discord",
            source_metadata={"discord_user": str(ctx.author), "channel": str(ctx.channel)}
        )
        
        if intent:
            embed = discord.Embed(
                title="✅ Joined Deal!",
                description=f"You've joined the deal! Check your dashboard to commit funds.",
                color=discord.Color.green()
            )
            embed.add_field(
                name="Next Steps",
                value=f"[Go to Dashboard](http://localhost:8000/dashboard?deal={deal_id})",
                inline=False
            )
            await ctx.send(embed=embed)
        else:
            await ctx.send(f"❌ Failed to join deal. The deal might not exist or is no longer active.")


@bot.command(name='help', help='Show bot commands')
async def help_command(ctx):
    """Show help message"""
    embed = discord.Embed(
        title="🛒 GroupBuy Bot Commands",
        description="AI-Powered Group Buying Platform",
        color=discord.Color.blue()
    )
    
    embed.add_field(
        name="!deals",
        value="Show all active GroupBuy deals",
        inline=False
    )
    
    embed.add_field(
        name="!search <product>",
        value="Search for deals on a specific product",
        inline=False
    )
    
    embed.add_field(
        name="!join <deal_id>",
        value="Join a specific deal by ID",
        inline=False
    )
    
    embed.add_field(
        name="Auto-Detection",
        value="I automatically detect when you mention group buys or buying intent and suggest relevant deals!",
        inline=False
    )
    
    embed.set_footer(text="Powered by GroupBuy - http://localhost:8000")
    
    await ctx.send(embed=embed)


def run_bot():
    """Run the Discord bot"""
    if not config.DISCORD_BOT_TOKEN:
        logger.error("DISCORD_BOT_TOKEN not set in environment variables!")
        return
    
    try:
        bot.run(config.DISCORD_BOT_TOKEN)
    except Exception as e:
        logger.error(f"Error running bot: {e}")


if __name__ == "__main__":
    run_bot()

