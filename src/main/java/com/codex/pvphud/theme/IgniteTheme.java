package com.codex.pvphud.theme;

public record IgniteTheme() implements Theme {
    public String id() { return "ignite"; }
    public String displayName() { return "PVPSE Ignite"; }
    public int background() { return 0xF010111A; }
    public int panel() { return 0xE91A1B27; }
    public int panelHeader() { return 0xFF292737; }
    public int accent() { return 0xFFFF7846; }
    public int accentSecondary() { return 0xFFFFB47E; }
    public int text() { return 0xFFF4F7FA; }
    public int mutedText() { return 0xFFA3ADBC; }
    public int danger() { return 0xFFFF4655; }
    public int glow() { return 0x20FF7846; }
}
