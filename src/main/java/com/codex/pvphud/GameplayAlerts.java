package com.codex.pvphud;

import java.util.*;
import java.lang.ref.WeakReference;
import net.minecraft.client.Minecraft;
import net.minecraft.world.item.Items;
import com.codex.pvphud.notification.NotificationManager;

/** Local, tick-cached warnings. Never changes inventory, inputs or server actions. */
final class GameplayAlerts {
    private final ThresholdAlert pearls=new ThresholdAlert(),totems=new ThresholdAlert(),apples=new ThresholdAlert();
    private final Set<Object> warnedEffects=new HashSet<>();
    private WeakReference<Object> player=new WeakReference<>(null),world=new WeakReference<>(null);
    private int lastTick=Integer.MIN_VALUE,stockEvents,potionEvents;
    int stockEvents(){return stockEvents;}int potionEvents(){return potionEvents;}
    void reset(){pearls.reset();totems.reset();apples.reset();warnedEffects.clear();lastTick=Integer.MIN_VALUE;}
    void tick(Minecraft mc,HudConfig config){
        if(player.get()!=mc.player||world.get()!=mc.level){reset();player=new WeakReference<>(mc.player);world=new WeakReference<>(mc.level);}
        if(mc.player==null||!mc.player.isAlive()||mc.player.isSpectator()||!config.enabled||mc.options.hideGui
                ||(config.hideOnDebug&&mc.getDebugOverlay().showDebugScreen())){reset();return;}
        if(mc.screen!=null)return;
        if(lastTick==mc.player.tickCount)return;lastTick=mc.player.tickCount;
        if(config.lowStockAlerts){
            int[] counts=new int[3];
            for(int i=0;i<36;i++)add(mc.player.getInventory().getItem(i),counts);
            add(mc.player.getOffhandItem(),counts);
            var text=new ArrayList<String>();
            if(pearls.update(counts[0],config.pearlLowThreshold))text.add("Pearl "+counts[0]);
            if(totems.update(counts[1],config.totemLowThreshold))text.add("Totem "+counts[1]);
            if(apples.update(counts[2],config.appleLowThreshold))text.add("Apple "+counts[2]);
            if(!text.isEmpty()){
                stockEvents++;
                if(config.notifications)NotificationManager.getInstance().pushCompact("Low supplies",String.join(" | ",text));
                if(config.lowStockSound)PvpAudio.supplyWarning();
            }
        }else{pearls.reset();totems.reset();apples.reset();}
        if(!config.potionExpiryAlerts){warnedEffects.clear();return;}
        var active=mc.player.getActiveEffects();
        warnedEffects.removeIf(key->active.stream().noneMatch(e->e.getEffect().equals(key)));
        for(var effect:active){
            Object key=effect.getEffect();
            if(effect.isInfiniteDuration()||effect.getDuration()>config.potionExpirySeconds*20){warnedEffects.remove(key);continue;}
            if(effect.showIcon()&&effect.getDuration()>0&&warnedEffects.add(key)){
                potionEvents++;if(config.potionExpirySound)PvpAudio.potionWarning();
            }
        }
    }
    private static void add(net.minecraft.world.item.ItemStack stack,int[] count){
        if(stack.is(Items.ENDER_PEARL))count[0]+=stack.getCount();
        else if(stack.is(Items.TOTEM_OF_UNDYING))count[1]+=stack.getCount();
        else if(stack.is(Items.GOLDEN_APPLE)||stack.is(Items.ENCHANTED_GOLDEN_APPLE))count[2]+=stack.getCount();
    }
}
