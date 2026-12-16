package com.codex.pvphud;

import net.minecraft.client.Minecraft;
import net.minecraft.client.gui.GuiGraphicsExtractor;
import net.minecraft.network.chat.Component;
import net.minecraft.world.entity.EquipmentSlot;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.Items;

/** Local player information only; no target scanning or server actions. */
final class PvpIndicators {
    private static final EquipmentSlot[] ARMOR = {
            EquipmentSlot.HEAD, EquipmentSlot.CHEST, EquipmentSlot.LEGS, EquipmentSlot.FEET
    };

    private static java.lang.ref.WeakReference<Object> resourcePlayer=new java.lang.ref.WeakReference<>(null),resourceWorld=new java.lang.ref.WeakReference<>(null);
    private static int resourceTick=Integer.MIN_VALUE;
    private static int[] resourceCounts=new int[4];
    private static Component resourceText=Component.empty();
    static void render(GuiGraphicsExtractor c, Minecraft client, HudConfig config) {
        if (client.player == null || client.screen != null || client.player.isSpectator()) return;
        int cx = c.guiWidth() / 2;
        int cy = c.guiHeight() / 2;
        if (config.showAttackCooldown) {
            float cooldown = Math.clamp(client.player.getAttackStrengthScale(0), 0, 1);
            // Only show while recharging, avoiding a permanent extra crosshair.
            if (cooldown < 1) {
                c.fill(cx - 12, cy + 14, cx + 12, cy + 17, 0xB0181D26);
                c.fill(cx - 12, cy + 14, cx - 12 + Math.round(24 * cooldown), cy + 17, config.accentColor());
            }
        }
        if (config.showShieldCooldown) {
            var shield = net.minecraft.world.item.Items.SHIELD.getDefaultInstance();
            if (client.player.getCooldowns().isOnCooldown(shield)) {
                float remaining = client.player.getCooldowns().getCooldownPercent(shield, 0);
                c.fill(cx-12,cy+19,cx+12,cy+22,0xB0181D26);
                c.fill(cx-12,cy+19,cx-12+Math.round(24*(1-remaining)),cy+22,0xFF60A5FA);
            }
        }
        if (config.itemCooldowns) {
            boolean pearl=client.player.getCooldowns().isOnCooldown(Items.ENDER_PEARL.getDefaultInstance());
            boolean apple=client.player.getCooldowns().isOnCooldown(Items.GOLDEN_APPLE.getDefaultInstance());
            boolean enchanted=client.player.getCooldowns().isOnCooldown(Items.ENCHANTED_GOLDEN_APPLE.getDefaultInstance());
            int total=(pearl?1:0)+(apple?1:0)+(enchanted?1:0),slot=0,left=cx-(total-1)*35;
            if(pearl)cooldown(c,client,Items.ENDER_PEARL,"PEARL",left+slot++*70,cy+34,0xFF82D8FF);
            if(apple)cooldown(c,client,Items.GOLDEN_APPLE,"GAPPLE",left+slot++*70,cy+34,0xFFFFD65A);
            if(enchanted)cooldown(c,client,Items.ENCHANTED_GOLDEN_APPLE,"ENCHANTED",left+slot*70,cy+34,0xFFFF8AE2);
        }
        if(config.potionTimeline) potionTimeline(c,client);
        if(config.bedwarsResources) resources(c,client);
        if(config.frameSpikeWarning) frameSpike(c,client,cx);
        int y = Math.max(8, c.guiHeight() / 5);
        if (config.showLowHealthWarning && client.player.isAlive()
                && client.player.getHealth() <= config.lowHealthThreshold) {
            warning(c, client, "LOW HEALTH", cx, y, config.dangerColor());
            y += 19;
        }
        boolean armorCardVisible = PvpHudClient.getInstance().hudManager().find("armor")
                .map(com.codex.pvphud.hud.HudElement::enabled).orElse(false);
        if (config.showArmorWarning && !armorCardVisible) {
            int lowest = 101;
            for (EquipmentSlot slot : ARMOR) {
                var stack = client.player.getItemBySlot(slot);
                if (!stack.isEmpty() && stack.isDamageableItem() && stack.getMaxDamage() > 0) {
                    lowest = Math.min(lowest, Math.round(100.0F * (stack.getMaxDamage() - stack.getDamageValue()) / stack.getMaxDamage()));
                }
            }
            if (lowest <= config.armorWarningPercent) {
                warning(c, client, "ARMOR LOW  " + lowest + "%", cx, y, 0xFFFFB454);
            }
        }
    }

    private static boolean cooldown(GuiGraphicsExtractor c,Minecraft client,Item item,String label,int cx,int y,int color){
        var stack=item.getDefaultInstance();
        if(!client.player.getCooldowns().isOnCooldown(stack))return false;
        float remaining=client.player.getCooldowns().getCooldownPercent(stack,0);
        int width=34,x=cx-width/2;
        c.fill(x,y,x+width,y+6,0xD0181D26);c.fill(x,y,x+Math.round(width*(1-remaining)),y+6,color);
        c.centeredText(client.font,Component.literal(label),cx,y-8,color);
        return true;
    }

    private static void potionTimeline(GuiGraphicsExtractor c,Minecraft client){
        int y=54;
        for(var effect:client.player.getActiveEffects().stream().filter(e->e.showIcon()).limit(5).toList()){
            int duration=Math.max(0,effect.getDuration()),width=Math.min(64,Math.max(8,duration/20));
            int color=effect.getEffect().value().isBeneficial()?0xFF62D99B:0xFFFF6B7A;
            int x=c.guiWidth()-70;c.fill(x,y,x+64,y+3,0xA0181D26);c.fill(x,y,x+width,y+3,color);y+=6;
        }
    }

    private static void resources(GuiGraphicsExtractor c,Minecraft client){
        if(resourcePlayer.get()!=client.player||resourceWorld.get()!=client.level){
            resourcePlayer=new java.lang.ref.WeakReference<>(client.player);resourceWorld=new java.lang.ref.WeakReference<>(client.level);resourceTick=Integer.MIN_VALUE;
        }
        if(resourceTick!=client.player.tickCount){
            resourceTick=client.player.tickCount;int[] next=new int[4];
            for(int i=0;i<36;i++)addResource(client.player.getInventory().getItem(i),next);
            addResource(client.player.getOffhandItem(),next);
            if(!java.util.Arrays.equals(next,resourceCounts))resourceText=Component.literal("Fe "+next[0]+"   Au "+next[1]+"   D "+next[2]+"   E "+next[3]);
            resourceCounts=next;
        }
        if(resourceCounts[0]+resourceCounts[1]+resourceCounts[2]+resourceCounts[3]==0)return;
        int cx=c.guiWidth()/2,y=c.guiHeight()-61,half=client.font.width(resourceText)/2+7;
        c.fill(cx-half,y-3,cx+half,y+11,0xC0181D26);c.centeredText(client.font,resourceText,cx,y,0xFFF1F5F9);
    }

    private static void addResource(net.minecraft.world.item.ItemStack stack,int[] count){
        if(stack.is(Items.IRON_INGOT))count[0]+=stack.getCount();else if(stack.is(Items.GOLD_INGOT))count[1]+=stack.getCount();
        else if(stack.is(Items.DIAMOND))count[2]+=stack.getCount();else if(stack.is(Items.EMERALD))count[3]+=stack.getCount();
    }

    private static void frameSpike(GuiGraphicsExtractor c,Minecraft client,int cx){
        var stats=FrameMonitor.stats();if(stats.count()<20)return;
        double last=FrameMonitor.lastMilliseconds(),average=stats.averageMs();
        if(last<Math.max(28,average*2.5))return;
        String text="FRAME SPIKE  "+Math.round(last)+" ms";int half=client.font.width(text)/2+7;
        c.fill(cx-half,7,cx+half,21,0xD0181D26);c.centeredText(client.font,Component.literal(text),cx,10,0xFFFFB454);
    }

    private static void warning(GuiGraphicsExtractor c, Minecraft client, String message, int cx, int y, int color) {
        int half = client.font.width(message) / 2 + 9;
        c.fill(cx - half, y - 4, cx + half, y + 13, 0xDE11161E);
        c.fill(cx - half, y - 4, cx - half + 2, y + 13, color);
        c.centeredText(client.font, Component.literal(message), cx, y, color);
    }
}
