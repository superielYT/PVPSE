package com.codex.pvphud.render;

import com.codex.pvphud.theme.Theme;
import net.minecraft.client.gui.GuiGraphicsExtractor;

public final class RenderUtil {
    private RenderUtil() {}

    public static void panel(GuiGraphicsExtractor context, int x, int y, int width, int height, Theme theme) {
        panel(context, x, y, width, height, theme, theme.panel(), true, true);
    }

    public static void panel(GuiGraphicsExtractor context, int x, int y, int width, int height,
                             Theme theme, int tint, boolean accents, boolean shadows) {
        if (width <= 0 || height <= 0) return;
        int opacity = tint >>> 24;
        if (RenderBudget.lightweight()) {
            context.fill(x, y, x + width, y + height, tint);
        } else {
            if (shadows && RenderBudget.menuQuality()==2) RoundedRenderer.fill(context, x, y + 2, width, height, 8,
                    ColorUtil.withAlpha(0, opacity / 5));
            RoundedRenderer.fill(context, x, y, width, height, 5, tint);
        }
        if (width > 18 && height > 8) {
            context.fill(x + 7, y, x + width - 7, y + 1, ColorUtil.withAlpha(0xFFFFFF, opacity / 14));
            if ("glass".equals(theme.id()) && !RenderBudget.lightweight()) {
                // Inner rim and cool lower reflection sell the glass depth without a costly blur pass.
                context.fill(x + 1, y + 5, x + 2, y + height - 4, ColorUtil.withAlpha(0xDDF4FF, Math.max(12, opacity / 5)));
                context.fill(x + 5, y + height - 2, x + width - 5, y + height - 1,
                        ColorUtil.withAlpha(theme.accentSecondary(), Math.max(10, opacity / 6)));
            }
            if (accents) {
                // A short ember signature instead of two full-width decorative lines.
                context.fill(x + 8, y, x + Math.min(width - 8, 24), y + 1,
                        ColorUtil.withAlpha(theme.accent(), Math.round(opacity * .8F)));
                context.fill(x + width - 9, y, x + width - 6, y + 1,
                        ColorUtil.withAlpha(theme.accentSecondary(), opacity / 3));
            }
        }
    }

    public static boolean hovered(double mouseX, double mouseY, int x, int y, int width, int height) {
        return mouseX >= x && mouseY >= y && mouseX < x + width && mouseY < y + height;
    }
}
