package com.codex.pvphud;

import java.util.EnumMap;
import net.minecraft.client.Minecraft;
import net.minecraft.client.resources.sounds.SimpleSoundInstance;
import net.minecraft.sounds.SoundEvents;

/** Short, rate-limited feedback layered on Minecraft's normal audio controls. */
public final class PvpAudio {
    private enum Cue { MENU, TOGGLE, HIT, ELIMINATION, WARNING, SUPPLIES, POTION }
    private static final EnumMap<Cue, Long> LAST = new EnumMap<>(Cue.class);
    private static HudConfig config;

    private PvpAudio() {}
    static void configure(HudConfig value) { config = value; }
    public static void menu() { play(Cue.MENU, 1.12F, 55); }
    public static void toggle(boolean enabled) { play(Cue.TOGGLE, enabled ? 1.45F : .82F, 80); }
    static void hit() { play(Cue.HIT, 1.75F, 45); }
    static void elimination() { play(Cue.ELIMINATION, 1.25F, 500); }
    static void supplyWarning(){play(Cue.SUPPLIES,.85F,2000);}
    static void potionWarning(){play(Cue.POTION,1.3F,1500);}
    static void warning() { play(Cue.WARNING, .68F, 1_500); }

    private static void play(Cue cue, float pitch, long cooldownMs) {
        HudConfig c = config;
        if (c == null || !c.soundEffects || c.soundVolume <= 0) return;
        if ((cue == Cue.MENU || cue == Cue.TOGGLE) && !c.menuSounds) return;
        if ((cue == Cue.HIT || cue == Cue.ELIMINATION || cue == Cue.WARNING || cue == Cue.SUPPLIES || cue == Cue.POTION) && !c.combatSounds) return;
        long now = System.currentTimeMillis();
        if (now - LAST.getOrDefault(cue, 0L) < cooldownMs) return;
        LAST.put(cue, now);
        Minecraft mc = Minecraft.getInstance();
        if (mc != null) mc.getSoundManager().play(SimpleSoundInstance.forUI(
                c.soundPack==2?SoundEvents.NOTE_BLOCK_PLING.value():c.soundPack==1?SoundEvents.NOTE_BLOCK_CHIME.value():switch(cue){case MENU -> SoundEvents.NOTE_BLOCK_HAT.value(); case TOGGLE -> SoundEvents.NOTE_BLOCK_PLING.value(); case HIT -> SoundEvents.NOTE_BLOCK_HAT.value(); case ELIMINATION -> SoundEvents.NOTE_BLOCK_CHIME.value(); default -> SoundEvents.NOTE_BLOCK_BASS.value();}, pitch, (c.soundPack==1?.55F:1F)*c.soundVolume / 100.0F));
    }
}
