package com.codex.pvphud;

import com.codex.pvphud.gui.PvpButton;
import com.codex.pvphud.theme.ThemeManager;
import net.minecraft.client.gui.GuiGraphicsExtractor;
import net.minecraft.client.gui.screens.Screen;
import net.minecraft.network.chat.Component;
import java.util.Locale;

public final class PerformanceCompareScreen extends Screen {
    private final Screen parent;
    private int resultStart=86;
    public PerformanceCompareScreen(Screen parent){super(com.codex.pvphud.gui.UiText.component("PERFORMANCE COMPARISON"));this.parent=parent;}
    @Override protected void init(){
        int w=Math.min(420,width-24),left=(width-w)/2,cols=w<370?3:5,third=(w-(cols-1)*4)/cols;resultStart=cols==3?107:86;
        String[] names={"Current","Balanced","Max","Turbo","Visual"};PerformanceMode[] modes={null,PerformanceMode.BALANCED,PerformanceMode.MAX,PerformanceMode.TURBO,PerformanceMode.VISUAL};
        for(int i=0;i<names.length;i++){final int index=i;var button=addRenderableWidget(PvpButton.styled(Component.literal("Measure "+names[i]),b->FrameMonitor.start(minecraft,names[index],modes[index])).bounds(left+(i%cols)*(third+4),55+(i/cols)*22,third,20).build());button.active=minecraft.player!=null&&!FrameMonitor.active();}
        addRenderableWidget(PvpButton.styled(com.codex.pvphud.gui.UiText.component("Cancel measurement"),b->{FrameMonitor.cancel(minecraft);rebuildWidgets();}).bounds(left,height-52,(w-4)/2,20).build());
        addRenderableWidget(PvpButton.styled(com.codex.pvphud.gui.UiText.component("Copy report"),b->minecraft.keyboardHandler.setClipboard(FrameMonitor.report())).bounds(left+(w+4)/2,height-52,(w-4)/2,20).build());
        addRenderableWidget(PvpButton.styled(com.codex.pvphud.gui.UiText.component("Done"),b->onClose()).bounds(left,height-28,w,20).build());
    }
    @Override public void extractRenderState(GuiGraphicsExtractor c,int mx,int my,float delta){
        var theme=ThemeManager.getInstance().getTheme();com.codex.pvphud.gui.MenuBackdrop.draw(c,width,height,theme);
        int left=Math.max(12,(width-420)/2);c.text(font,title,left,12,theme.accent());
        c.text(font,"Stay in the same spot and keep your view still.",left,29,theme.text());
        c.text(font,"3s warmup + 15s gameplay. Options restore afterward.",left,41,theme.mutedText());
        int y=resultStart;
        for(var r:FrameMonitor.results()){
            if(y+22>height-58)break;
            String line=String.format(Locale.ROOT,"%s: %.0f FPS | %.0f 1%% low",r.label(),r.stats().fps(),r.stats().lowOnePercent());
            c.text(font,line,left,y,theme.text());c.text(font,String.format(Locale.ROOT,"p95 %.1fms | p99 %.1fms | view %d",r.stats().p95(),r.stats().p99(),r.view()),left,y+11,theme.mutedText());y+=28;
        }
        if(FrameMonitor.results().isEmpty())c.text(font,"No measurements yet. Real results appear here.",left,resultStart+5,theme.mutedText());
        if(FrameMonitor.active())c.text(font,FrameMonitor.progress()+" (menus pause)",left,Math.min(Math.max(y,110),height-65),theme.accent());
        super.extractRenderState(c,mx,my,delta);
    }
    @Override public void onClose(){minecraft.setScreen(parent);}
}
