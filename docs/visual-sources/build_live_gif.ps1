# Reproducible 20fps anti-aliased live showcase GIF builder for Quodlibet.
# Uses built-in .NET System.Drawing (GDI+ HighQuality vector & ClearType rendering) + FFmpeg palettegen/paletteuse.
param(
    [string]$OutGif = (Join-Path $PSScriptRoot "..\media\quodlibet-live.gif"),
    [string]$TempDir = ""
)

$ErrorActionPreference = "Stop"

if (-not $TempDir) {
    $TempDir = Join-Path ([System.IO.Path]::GetTempPath()) ("quodlibet_gif_" + [System.Guid]::NewGuid().ToString("N"))
}
New-Item -ItemType Directory -Force -Path $TempDir | Out-Null

$csharp = @"
using System;
using System.IO;
using System.Drawing;
using System.Drawing.Drawing2D;
using System.Drawing.Imaging;
using System.Drawing.Text;

public static class QuodlibetGifRenderer
{
    static Color Hex(int rgb, int a = 255)
    {
        return Color.FromArgb(a, (rgb >> 16) & 0xFF, (rgb >> 8) & 0xFF, rgb & 0xFF);
    }

    static Color Lerp(Color c1, Color c2, float t)
    {
        t = Math.Max(0f, Math.Min(1f, t));
        return Color.FromArgb(
            (int)(c1.A + (c2.A - c1.A) * t),
            (int)(c1.R + (c2.R - c1.R) * t),
            (int)(c1.G + (c2.G - c1.G) * t),
            (int)(c1.B + (c2.B - c1.B) * t)
        );
    }

    static float EaseOutCubic(float x)
    {
        x = Math.Max(0f, Math.Min(1f, x));
        float u = 1f - x;
        return 1f - u * u * u;
    }

    static float SmoothStep(float a, float b, float v)
    {
        float t = Math.Max(0f, Math.Min(1f, (v - a) / Math.Max(0.0001f, b - a)));
        return t * t * (3f - 2f * t);
    }

    static GraphicsPath RoundRect(RectangleF r, float rad)
    {
        GraphicsPath p = new GraphicsPath();
        float d = rad * 2f;
        if (rad <= 0.5f) { p.AddRectangle(r); return p; }
        p.AddArc(r.X, r.Y, d, d, 180, 90);
        p.AddArc(r.Right - d, r.Y, d, d, 270, 90);
        p.AddArc(r.Right - d, r.Bottom - d, d, d, 0, 90);
        p.AddArc(r.X, r.Bottom - d, d, d, 90, 90);
        p.CloseFigure();
        return p;
    }

    static void FillRound(Graphics g, Brush b, float x, float y, float w, float h, float r)
    {
        using (GraphicsPath p = RoundRect(new RectangleF(x, y, w, h), r)) g.FillPath(b, p);
    }

    static void DrawRound(Graphics g, Pen pen, float x, float y, float w, float h, float r)
    {
        using (GraphicsPath p = RoundRect(new RectangleF(x, y, w, h), r)) g.DrawPath(pen, p);
    }

    public static void CropIllustration(string srcPath, string dstPath)
    {
        using (Image src = Image.FromFile(srcPath))
        {
            int cropMargin = (int)(src.Width * 0.052f);
            int cropSize = src.Width - cropMargin * 2;
            int outSize = 560;
            using (Bitmap dst = new Bitmap(outSize, outSize, PixelFormat.Format32bppArgb))
            using (Graphics g = Graphics.FromImage(dst))
            {
                g.Clear(Color.Transparent);
                g.SmoothingMode = SmoothingMode.HighQuality;
                g.InterpolationMode = InterpolationMode.HighQualityBicubic;
                using (GraphicsPath clip = RoundRect(new RectangleF(2, 2, outSize - 4, outSize - 4), 34f))
                {
                    g.SetClip(clip);
                    g.DrawImage(src, new Rectangle(0, 0, outSize, outSize), new Rectangle(cropMargin, cropMargin, cropSize, cropSize), GraphicsUnit.Pixel);
                    g.ResetClip();
                    using (Pen border = new Pen(Hex(0x2B2F45, 220), 2.5f)) g.DrawPath(border, clip);
                }
                dst.Save(dstPath, ImageFormat.Png);
            }
        }
    }

    public static void RenderAllFrames(string outDir)
    {
        int W = 1280, H = 620;
        int fps = 20;
        int framesPerScene = 72; // 3.6s per scene
        int totalFrames = framesPerScene * 3; // 10.8s loop

        using (Font fMono = new Font("Consolas", 13.5f, FontStyle.Regular, GraphicsUnit.Pixel))
        using (Font fMonoBold = new Font("Consolas", 13.5f, FontStyle.Bold, GraphicsUnit.Pixel))
        using (Font fMonoSm = new Font("Consolas", 11.5f, FontStyle.Bold, GraphicsUnit.Pixel))
        using (Font fSansBold = new Font("Microsoft YaHei UI", 15.5f, FontStyle.Bold, GraphicsUnit.Pixel))
        using (Font fSansSm = new Font("Microsoft YaHei UI", 12.5f, FontStyle.Regular, GraphicsUnit.Pixel))
        using (Font fTitle = new Font("Consolas", 12.5f, FontStyle.Bold, GraphicsUnit.Pixel))
        {
            for (int frame = 0; frame < totalFrames; frame++)
            {
                int scene = frame / framesPerScene;
                float localT = (frame % framesPerScene) / (float)fps; // 0..3.6s
                float normT = (frame % framesPerScene) / (float)framesPerScene;

                // Smooth cross-fade transition envelope at scene start/end
                float alphaEnv = SmoothStep(0f, 0.10f, normT) * (1f - SmoothStep(0.91f, 1.0f, normT));

                using (Bitmap bmp = new Bitmap(W, H, PixelFormat.Format24bppRgb))
                using (Graphics g = Graphics.FromImage(bmp))
                {
                    g.SmoothingMode = SmoothingMode.HighQuality;
                    g.TextRenderingHint = TextRenderingHint.ClearTypeGridFit;
                    g.Clear(Hex(0x090A0F));

                    // Outer Chassis
                    using (SolidBrush chassisB = new SolidBrush(Hex(0x0D0E15)))
                        FillRound(g, chassisB, 10, 10, W - 20, H - 20, 18);
                    using (Pen chassisP = new Pen(Hex(0x25283B), 2f))
                        DrawRound(g, chassisP, 10, 10, W - 20, H - 20, 18);

                    // Top Header Bar
                    using (Pen lineP = new Pen(Hex(0x1E2030), 1.5f))
                        g.DrawLine(lineP, 12, 56, W - 12, 56);

                    Color[] dots = new Color[] { Hex(0x4758FF), Hex(0x2EE6B8), Hex(0xFF5A26) };
                    for (int i = 0; i < 3; i++)
                    {
                        using (SolidBrush db = new SolidBrush(dots[i]))
                            g.FillEllipse(db, 30 + i * 18, 28, 10, 10);
                    }
                    using (SolidBrush tb = new SolidBrush(Hex(0x7C829D)))
                        g.DrawString("QUODLIBET // LIVE CARTRIDGE STAGE", fTitle, tb, 96, 25);

                    // Top-Right Scene Indicator Tabs
                    string[] tabLabels = new string[] { "01 · PDF PROBE", "02 · R SCIENTIFIC", "03 · ALP GATE" };
                    Color[] tabAccents = new Color[] { Hex(0xFF5A26), Hex(0x2EE6B8), Hex(0x4758FF) };
                    float tabX = W - 472;
                    for (int i = 0; i < 3; i++)
                    {
                        bool active = (i == scene);
                        Color ac = tabAccents[i];
                        using (SolidBrush bg = new SolidBrush(active ? Color.FromArgb(46, ac) : Hex(0x141622)))
                            FillRound(g, bg, tabX, 19, 142, 27, 7);
                        using (Pen bp = new Pen(active ? ac : Hex(0x26293C), 1.3f))
                            DrawRound(g, bp, tabX, 19, 142, 27, 7);
                        using (SolidBrush fg = new SolidBrush(active ? Hex(0xF5F6FA) : Hex(0x6B7089)))
                            g.DrawString(tabLabels[i], fMonoSm, fg, tabX + 13, 25.5f);
                        tabX += 152;
                    }

                    // Left Terminal Pane (x=28..524) & Right Visual Stage (x=544..1252)
                    RectangleF termRect = new RectangleF(28, 74, 496, 510);
                    RectangleF stageRect = new RectangleF(542, 74, 710, 510);

                    using (SolidBrush termBg = new SolidBrush(Hex(0x07080C)))
                        FillRound(g, termBg, termRect.X, termRect.Y, termRect.Width, termRect.Height, 13);
                    using (Pen termBorder = new Pen(Hex(0x1E2133), 1.5f))
                        DrawRound(g, termBorder, termRect.X, termRect.Y, termRect.Width, termRect.Height, 13);

                    using (SolidBrush stageBg = new SolidBrush(Hex(0x10121C)))
                        FillRound(g, stageBg, stageRect.X, stageRect.Y, stageRect.Width, stageRect.Height, 13);
                    using (Pen stageBorder = new Pen(Hex(0x23273B), 1.5f))
                        DrawRound(g, stageBorder, stageRect.X, stageRect.Y, stageRect.Width, stageRect.Height, 13);

                    // Subtle dot matrix grid on Right Stage
                    using (SolidBrush gridDot = new SolidBrush(Hex(0x1E2235)))
                    {
                        for (int gx = (int)stageRect.X + 24; gx < stageRect.Right - 16; gx += 26)
                            for (int gy = (int)stageRect.Y + 24; gy < stageRect.Bottom - 16; gy += 26)
                                g.FillRectangle(gridDot, gx, gy, 2, 2);
                    }

                    if (scene == 0)
                        DrawScenePdf(g, termRect, stageRect, localT, alphaEnv, fMono, fMonoBold, fMonoSm, fSansBold, fSansSm);
                    else if (scene == 1)
                        DrawScenePlot(g, termRect, stageRect, localT, alphaEnv, fMono, fMonoBold, fMonoSm, fSansBold, fSansSm);
                    else
                        DrawSceneAlp(g, termRect, stageRect, localT, alphaEnv, fMono, fMonoBold, fMonoSm, fSansBold, fSansSm);

                    // Bottom global progress bar
                    float progW = (W - 56) * (frame / (float)totalFrames);
                    using (SolidBrush pbTrack = new SolidBrush(Hex(0x171926)))
                        FillRound(g, pbTrack, 28, H - 22, W - 56, 4, 2);
                    using (SolidBrush pbFill = new SolidBrush(tabAccents[scene]))
                        FillRound(g, pbFill, 28, H - 22, Math.Max(8f, progW), 4, 2);

                    string filePath = Path.Combine(outDir, string.Format("frame_{0:D4}.png", frame));
                    bmp.Save(filePath, ImageFormat.Png);
                }
            }
        }
    }

    static void DrawTerminalTyping(Graphics g, RectangleF r, float localT, Color accent, string badge, string titleZh, string cmd, string[] outLines, Color[] outColors, Font fMono, Font fMonoBold, Font fMonoSm, Font fSansBold)
    {
        using (SolidBrush bBg = new SolidBrush(Color.FromArgb(40, accent)))
            FillRound(g, bBg, r.X + 20, r.Y + 20, 192, 24, 5);
        using (SolidBrush bFg = new SolidBrush(accent))
            g.DrawString(badge, fMonoSm, bFg, r.X + 29, r.Y + 25);

        using (SolidBrush tFg = new SolidBrush(Hex(0xF2F4FA)))
            g.DrawString(titleZh, fSansBold, tFg, r.X + 20, r.Y + 56);

        // Prompt line with typing effect (0.05s..1.05s)
        float typeProg = Math.Max(0f, Math.Min(1f, (localT - 0.05f) / 0.95f));
        int chars = (int)Math.Round(cmd.Length * typeProg);
        string shownCmd = cmd.Substring(0, chars);

        using (SolidBrush pBrush = new SolidBrush(accent))
            g.DrawString("$", fMonoBold, pBrush, r.X + 20, r.Y + 102);
        using (SolidBrush cBrush = new SolidBrush(Hex(0xE5E8F5)))
            g.DrawString(shownCmd, fMono, cBrush, r.X + 38, r.Y + 102);

        if (localT < 1.15f || ((int)(localT * 4) % 2 == 0))
        {
            SizeF sz = g.MeasureString(shownCmd, fMono);
            float cx = r.X + 38 + (shownCmd.Length == 0 ? 0 : sz.Width - 4);
            if (localT < 1.15f)
            {
                using (SolidBrush cur = new SolidBrush(accent))
                    g.FillRectangle(cur, cx, r.Y + 104, 8, 15);
            }
        }

        // Output lines cascade starting at t = 1.10s
        float y = r.Y + 144;
        for (int i = 0; i < outLines.Length; i++)
        {
            float appearT = 1.10f + i * 0.23f;
            if (localT >= appearT)
            {
                int a = (int)(255 * SmoothStep(appearT, appearT + 0.16f, localT));
                using (SolidBrush lb = new SolidBrush(Color.FromArgb(a, outColors[i])))
                    g.DrawString(outLines[i], fMono, lb, r.X + 22, y);
            }
            y += 28;
        }

        // Bottom Boundary Note inside terminal
        using (SolidBrush footBg = new SolidBrush(Hex(0x10131E)))
            FillRound(g, footBg, r.X + 18, r.Bottom - 62, r.Width - 36, 42, 8);
        using (Pen footP = new Pen(Color.FromArgb(90, accent), 1f))
            DrawRound(g, footP, r.X + 18, r.Bottom - 62, r.Width - 36, 42, 8);
    }

    static void DrawScenePdf(Graphics g, RectangleF term, RectangleF stage, float t, float env, Font fMono, Font fMonoBold, Font fMonoSm, Font fSansBold, Font fSansSm)
    {
        Color accent = Hex(0xFF5A26);
        Color mint = Hex(0x2EE6B8);
        Color klein = Hex(0x4758FF);

        string[] lines = new string[] {
            "Pages: 3  |  Backend: PyMuPDF (auto)",
            "────────────────────────────────────────",
            "p01 : 148 chars  ->  Route A [text]",
            "p02 : 162 chars  ->  Route A [text]",
            "p03 :   0 chars  ->  Route B [render]",
            "────────────────────────────────────────",
            "✓ Saved output/text/all.md (## p1..p2)",
            "✓ Flagged p3 for visual render (not blank)"
        };
        Color[] cols = new Color[] {
            Hex(0xA6ADCB), Hex(0x343852), mint, mint, accent, Hex(0x343852), Hex(0xE2E6F5), accent
        };

        DrawTerminalTyping(g, term, t, accent, "QL-03 // PDF-TO-NOTES", "先按页探测文字层，拒绝误判无字图形页", "python pdf_tools.py probe field-notes.pdf", lines, cols, fMono, fMonoBold, fMonoSm, fSansBold);
        using (SolidBrush fb = new SolidBrush(Hex(0x9BA2C0)))
            g.DrawString("GATE: 先 probe 后分流 · 页面渲染绝不冒充 OCR", fSansSm, fb, term.X + 32, term.Bottom - 49);

        // Right Stage: 3 Floating Document Cards + Sweeping Laser Scanner
        string[] pTitles = new string[] { "PAGE 01", "PAGE 02", "PAGE 03" };
        for (int i = 0; i < 3; i++)
        {
            float slide = EaseOutCubic((t - i * 0.12f) / 0.55f);
            float cardW = 192, cardH = 264;
            float cx = stage.X + 42 + i * 218;
            float cy = stage.Y + 92 + (1f - slide) * 28f;

            // Shadow & Page Card
            using (SolidBrush sh = new SolidBrush(Hex(0x07080D, 170)))
                FillRound(g, sh, cx + 6, cy + 8, cardW, cardH, 12);
            using (SolidBrush pg = new SolidBrush(Hex(0x161928)))
                FillRound(g, pg, cx, cy, cardW, cardH, 12);

            bool isGraphicPage = (i == 2);
            float scanTrigger = 0.85f + i * 0.55f;
            bool scanned = t > scanTrigger + 0.35f;

            Color borderCol = !scanned ? Hex(0x2B3048) : (isGraphicPage ? accent : mint);
            using (Pen bp = new Pen(borderCol, scanned ? 2.2f : 1.4f))
                DrawRound(g, bp, cx, cy, cardW, cardH, 12);

            using (SolidBrush hb = new SolidBrush(Hex(0x7D84A3)))
                g.DrawString(pTitles[i], fMonoSm, hb, cx + 16, cy + 16);

            if (!isGraphicPage)
            {
                // Selectable text lines lighting up as laser passes
                int[] widths = new int[] { 142, 118, 150, 96, 136, 148, 110, 128 };
                for (int r = 0; r < widths.Length; r++)
                {
                    float ly = cy + 54 + r * 19;
                    Color lc = scanned ? Color.FromArgb(215, mint) : Hex(0x3B415E);
                    using (SolidBrush lb = new SolidBrush(lc))
                        FillRound(g, lb, cx + 18, ly, widths[r], 6, 3);
                }
            }
            else
            {
                // Page 3: Pure geometric vector art (circles, Bezier wave, color blocks - zero text!)
                using (SolidBrush b1 = new SolidBrush(Color.FromArgb(210, klein)))
                    FillRound(g, b1, cx + 20, cy + 54, 72, 62, 10);
                using (SolidBrush b2 = new SolidBrush(Color.FromArgb(210, accent)))
                    g.FillEllipse(b2, cx + 106, cy + 52, 64, 64);
                using (Pen wp = new Pen(mint, 3.2f))
                {
                    g.DrawBezier(wp, cx + 20, cy + 166, cx + 70, cy + 122, cx + 120, cy + 208, cx + 170, cy + 150);
                }
                using (SolidBrush b3 = new SolidBrush(Hex(0x272C44)))
                    FillRound(g, b3, cx + 20, cy + 196, 150, 16, 5);
            }

            // Sweeping laser beam across each page
            if (t >= scanTrigger && t <= scanTrigger + 0.50f)
            {
                float prog = (t - scanTrigger) / 0.50f;
                float beamY = cy + 16 + prog * (cardH - 32);
                Color beamCol = isGraphicPage ? accent : mint;
                using (LinearGradientBrush glow = new LinearGradientBrush(new PointF(cx, beamY - 22), new PointF(cx, beamY + 4), Color.FromArgb(0, beamCol), Color.FromArgb(110, beamCol)))
                    g.FillRectangle(glow, cx + 3, beamY - 22, cardW - 6, 24);
                using (Pen laser = new Pen(beamCol, 2.8f))
                    g.DrawLine(laser, cx + 4, beamY, cx + cardW - 4, beamY);
            }

            // Routing Result Pill below each page
            if (scanned)
            {
                float pop = EaseOutCubic((t - (scanTrigger + 0.35f)) / 0.25f);
                Color tagCol = isGraphicPage ? accent : mint;
                string tagText = isGraphicPage ? "RENDER PNG ↗" : string.Format("TEXT ## p{0} ✓", i + 1);
                using (SolidBrush tbg = new SolidBrush(Color.FromArgb((int)(48 * pop), tagCol)))
                    FillRound(g, tbg, cx + 16, cy + cardH + 18, cardW - 32, 32, 8);
                using (Pen tp = new Pen(Color.FromArgb((int)(220 * pop), tagCol), 1.5f))
                    DrawRound(g, tp, cx + 16, cy + cardH + 18, cardW - 32, 32, 8);
                using (SolidBrush tfg = new SolidBrush(Color.FromArgb((int)(255 * pop), tagCol)))
                    g.DrawString(tagText, fMonoBold, tfg, cx + 34, cy + cardH + 26);
            }
        }

        using (SolidBrush stTitle = new SolidBrush(Hex(0xE8ECF8)))
            g.DrawString("三页混合 PDF 自动分流：前两页保留页码抽正文，第三页转原页渲染", fSansBold, stTitle, stage.X + 42, stage.Y + 32);
    }

    static void DrawScenePlot(Graphics g, RectangleF term, RectangleF stage, float t, float env, Font fMono, Font fMonoBold, Font fMonoSm, Font fSansBold, Font fSansSm)
    {
        Color mint = Hex(0x2EE6B8);
        Color klein = Hex(0x5566FF);
        Color coral = Hex(0xFF6B4A);
        Color gold = Hex(0xF6C453);

        string[] lines = new string[] {
            "Private book roots : <empty> (standalone OK)",
            "Theme              : theme_academic_clean()",
            "Palettes           : Hiroshige / Okabe-Ito",
            "────────────────────────────────────────",
            "✓ Exported figure_density-clean.pdf",
            "✓ Exported figure_density-annotated.png",
            "  (300 DPI + vector, zero install side-effects)"
        };
        Color[] cols = new Color[] {
            Hex(0xA6ADCB), mint, gold, Hex(0x343852), Hex(0xE2E6F5), mint, Hex(0x8E96B8)
        };

        DrawTerminalTyping(g, term, t, mint, "QL-02 // R-ACADEMIC-PLOTS", "平滑分布曲线与置信带，双版本同步出图", "Rscript render_figure.R --palette=hiroshige", lines, cols, fMono, fMonoBold, fMonoSm, fSansBold);
        using (SolidBrush fb = new SolidBrush(Hex(0x9BA2C0)))
            g.DrawString("GATE: 零私人书库也可直接出图 · 同时产出净图与说明图", fSansSm, fb, term.X + 32, term.Bottom - 49);

        // Smooth palette morphing across time (Cassatt -> Hiroshige -> Okabe-Ito)
        float morph = SmoothStep(1.1f, 2.3f, t);
        Color cA = Lerp(Hex(0x7B88E8), mint, morph);
        Color cB = Lerp(Hex(0xD98276), coral, morph);
        Color cC = Lerp(Hex(0x9AA5C4), klein, morph);

        bool annotated = (t >= 2.05f);
        string modeLabel = annotated ? "MODE: -annotated (带统计判读)" : "MODE: -clean (论文净图)";
        Color modeCol = annotated ? gold : mint;

        using (SolidBrush stTitle = new SolidBrush(Hex(0xE8ECF8)))
            g.DrawString("出版级分布曲线、置信误差与双版本自动标注", fSansBold, stTitle, stage.X + 36, stage.Y + 28);

        using (SolidBrush mBg = new SolidBrush(Color.FromArgb(42, modeCol)))
            FillRound(g, mBg, stage.Right - 252, stage.Y + 24, 218, 28, 7);
        using (Pen mPen = new Pen(modeCol, 1.3f))
            DrawRound(g, mPen, stage.Right - 252, stage.Y + 24, 218, 28, 7);
        using (SolidBrush mFg = new SolidBrush(modeCol))
            g.DrawString(modeLabel, fMonoSm, mFg, stage.Right - 240, stage.Y + 31);

        // Plot Canvas Box
        RectangleF plot = new RectangleF(stage.X + 44, stage.Y + 76, stage.Width - 88, 376);
        using (SolidBrush pBg = new SolidBrush(Hex(0x0B0D14)))
            FillRound(g, pBg, plot.X, plot.Y, plot.Width, plot.Height, 12);
        using (Pen pBorder = new Pen(Hex(0x24283D), 1.4f))
            DrawRound(g, pBorder, plot.X, plot.Y, plot.Width, plot.Height, 12);

        float axL = plot.X + 54, axR = plot.Right - 34;
        float axT = plot.Y + 36, axB = plot.Bottom - 48;
        float pw = axR - axL, ph = axB - axT;

        // Horizontal subtle reference lines
        using (Pen gridP = new Pen(Hex(0x1A1E2E), 1f))
        {
            for (int k = 1; k <= 4; k++)
            {
                float gy = axB - ph * (k / 4.5f);
                g.DrawLine(gridP, axL, gy, axR, gy);
            }
        }

        // Axes
        using (Pen axP = new Pen(Hex(0x565D7A), 1.8f))
        {
            g.DrawLine(axP, axL, axT, axL, axB);
            g.DrawLine(axP, axL, axB, axR, axB);
        }

        float rise = EaseOutCubic((t - 0.15f) / 0.95f);

        // Draw 3 smooth overlapping Gaussian / Multimodal Density Curves!
        int N = 90;
        float[][] paramsList = new float[][] {
            new float[] { 0.30f, 0.13f, 0.62f, 0.68f, 0.15f, 0.22f },
            new float[] { 0.50f, 0.14f, 0.86f, 0.22f, 0.10f, 0.18f },
            new float[] { 0.71f, 0.12f, 0.74f, 0.38f, 0.16f, 0.20f }
        };
        Color[] curveCols = new Color[] { cC, cA, cB };

        for (int c = 0; c < 3; c++)
        {
            PointF[] curvePts = new PointF[N];
            PointF[] polyPts = new PointF[N + 2];
            polyPts[0] = new PointF(axL, axB);
            for (int i = 0; i < N; i++)
            {
                float u = i / (float)(N - 1);
                float g1 = paramsList[c][2] * (float)Math.Exp(-Math.Pow((u - paramsList[c][0]) / paramsList[c][1], 2));
                float g2 = paramsList[c][5] * (float)Math.Exp(-Math.Pow((u - paramsList[c][3]) / paramsList[c][4], 2));
                float val = Math.Min(0.95f, g1 + g2) * rise;
                float px = axL + u * pw;
                float py = axB - val * ph;
                curvePts[i] = new PointF(px, py);
                polyPts[i + 1] = new PointF(px, py);
            }
            polyPts[N + 1] = new PointF(axR, axB);

            using (LinearGradientBrush fillB = new LinearGradientBrush(new PointF(axL, axT), new PointF(axL, axB + 2), Color.FromArgb(95, curveCols[c]), Color.FromArgb(6, curveCols[c])))
                g.FillPolygon(fillB, polyPts);
            using (Pen cp = new Pen(curveCols[c], 3.0f))
                g.DrawLines(cp, curvePts);
        }

        // Overlaid empirical observation markers with 95% CI error bars
        float ptsAppear = SmoothStep(0.75f, 1.35f, t);
        if (ptsAppear > 0.02f)
        {
            float[] ux = new float[] { 0.14f, 0.28f, 0.42f, 0.52f, 0.66f, 0.80f };
            float[] uy = new float[] { 0.24f, 0.58f, 0.72f, 0.90f, 0.66f, 0.42f };
            for (int i = 0; i < ux.Length; i++)
            {
                float px = axL + ux[i] * pw;
                float py = axB - uy[i] * rise * ph;
                int a = (int)(240 * ptsAppear);
                using (Pen ep = new Pen(Color.FromArgb(a, Hex(0xE2E6F5)), 1.6f))
                {
                    g.DrawLine(ep, px, py - 16 * ptsAppear, px, py + 16 * ptsAppear);
                    g.DrawLine(ep, px - 5, py - 16 * ptsAppear, px + 5, py - 16 * ptsAppear);
                    g.DrawLine(ep, px - 5, py + 16 * ptsAppear, px + 5, py + 16 * ptsAppear);
                }
                using (SolidBrush db = new SolidBrush(Hex(0x0B0D14)))
                    g.FillEllipse(db, px - 5, py - 5, 10, 10);
                using (Pen dp = new Pen(Color.FromArgb(a, gold), 2.4f))
                    g.DrawEllipse(dp, px - 5, py - 5, 10, 10);
            }
        }

        // Snap-in Annotation Callout when switching from -clean to -annotated!
        if (annotated)
        {
            float pop = EaseOutCubic((t - 2.05f) / 0.35f);
            float peakX = axL + 0.50f * pw;
            float peakY = axB - 0.88f * ph;
            using (Pen callP = new Pen(Color.FromArgb((int)(230 * pop), gold), 1.8f))
            {
                callP.DashStyle = DashStyle.Dash;
                g.DrawLine(callP, peakX, peakY, peakX + 58, peakY - 34);
            }
            using (SolidBrush cBg = new SolidBrush(Color.FromArgb((int)(235 * pop), Hex(0x1B1E2E))))
                FillRound(g, cBg, peakX + 60, peakY - 56, 198, 46, 8);
            using (Pen cBo = new Pen(Color.FromArgb((int)(240 * pop), gold), 1.5f))
                DrawRound(g, cBo, peakX + 60, peakY - 56, 198, 46, 8);
            using (SolidBrush cFg = new SolidBrush(Color.FromArgb((int)(255 * pop), gold)))
                g.DrawString("Peak Δ = +26.1%", fMonoBold, cFg, peakX + 72, peakY - 49);
            using (SolidBrush cSub = new SolidBrush(Color.FromArgb((int)(230 * pop), Hex(0xD5DAF0))))
                g.DrawString("95% CI · paired Z-score", fMonoSm, cSub, peakX + 72, peakY - 30);
        }

        // Palette Swatch Strip at bottom of plot
        Color[] sw = new Color[] { cC, cA, cB, gold, Hex(0x8E9BFF) };
        for (int i = 0; i < sw.Length; i++)
        {
            using (SolidBrush sb = new SolidBrush(sw[i]))
                FillRound(g, sb, axL + i * 32, plot.Bottom - 28, 24, 12, 3);
        }
        using (SolidBrush axLbl = new SolidBrush(Hex(0x7D84A3)))
            g.DrawString("PALETTE: OKABE-ITO / HIROSHIGE  ·  VECTOR PDF + 300 DPI PNG", fMonoSm, axLbl, axL + 175, plot.Bottom - 29);
    }

    static void DrawSceneAlp(Graphics g, RectangleF term, RectangleF stage, float t, float env, Font fMono, Font fMonoBold, Font fMonoSm, Font fSansBold, Font fSansSm)
    {
        Color klein = Hex(0x5566FF);
        Color mint = Hex(0x2EE6B8);
        Color amber = Hex(0xF6C453);
        Color verm = Hex(0xFF5A26);

        string[] lines = new string[] {
            "Model: junction_899.alp  (XML static read)",
            "────────────────────────────────────────",
            "✓ RoadNetwork    : 4 approaches, 12 lanes",
            "✓ LaneConnectors : 16/16 valid IDs",
            "✓ StopLines      : 4 phase-linked gates",
            "✓ Relative media : portable (0 broken)",
            "────────────────────────────────────────",
            "! GATE L1 PASS   : Open AnyLogic IDE for L2"
        };
        Color[] cols = new Color[] {
            Hex(0xA6ADCB), Hex(0x343852), mint, mint, mint, mint, Hex(0x343852), amber
        };

        DrawTerminalTyping(g, term, t, klein, "QL-01 // ANYLOGIC-MODELING", "原生 .alp 路网对象静态盘点与仿真门控", "python inspect_model.py junction.alp --json", lines, cols, fMono, fMonoBold, fMonoSm, fSansBold);
        using (SolidBrush fb = new SolidBrush(Hex(0x9BA2C0)))
            g.DrawString("GATE: 静态脚本仅证 XML 引用完整 ≠ 真机运行通过", fSansSm, fb, term.X + 32, term.Bottom - 49);

        using (SolidBrush stTitle = new SolidBrush(Hex(0xE8ECF8)))
            g.DrawString("原生道路对象、转向连接线与信号停止线静态扫描", fSansBold, stTitle, stage.X + 36, stage.Y + 28);

        // Animated 4-Way Urban Intersection Vector Blueprint
        float cx = stage.X + stage.Width * 0.50f;
        float cy = stage.Y + 244;
        float roadHalf = 54f;
        float armLen = 235f;

        // Road arms
        using (SolidBrush roadB = new SolidBrush(Hex(0x171A28)))
        {
            g.FillRectangle(roadB, cx - armLen, cy - roadHalf, armLen * 2, roadHalf * 2);
            g.FillRectangle(roadB, cx - roadHalf, cy - 165, roadHalf * 2, 330);
        }
        using (Pen curbP = new Pen(Hex(0x343B59), 2f))
        {
            // Curbs outside intersection box
            g.DrawLine(curbP, cx - armLen, cy - roadHalf, cx - roadHalf, cy - roadHalf);
            g.DrawLine(curbP, cx + roadHalf, cy - roadHalf, cx + armLen, cy - roadHalf);
            g.DrawLine(curbP, cx - armLen, cy + roadHalf, cx - roadHalf, cy + roadHalf);
            g.DrawLine(curbP, cx + roadHalf, cy + roadHalf, cx + armLen, cy + roadHalf);

            g.DrawLine(curbP, cx - roadHalf, cy - 165, cx - roadHalf, cy - roadHalf);
            g.DrawLine(curbP, cx + roadHalf, cy - 165, cx + roadHalf, cy - roadHalf);
            g.DrawLine(curbP, cx - roadHalf, cy + roadHalf, cx - roadHalf, cy + 165);
            g.DrawLine(curbP, cx + roadHalf, cy + roadHalf, cx + roadHalf, cy + 165);
        }

        // Center divider & lane dashes
        using (Pen centerP = new Pen(Hex(0x4758FF, 130), 1.6f))
        {
            g.DrawLine(centerP, cx - armLen, cy, cx - roadHalf - 6, cy);
            g.DrawLine(centerP, cx + roadHalf + 6, cy, cx + armLen, cy);
            g.DrawLine(centerP, cx, cy - 165, cx, cy - roadHalf - 6);
            g.DrawLine(centerP, cx, cy + roadHalf + 6, cx, cy + 165);
        }

        // Curved internal AnyLogic LaneConnectors inside junction box!
        using (Pen connP = new Pen(Color.FromArgb(150, klein), 2.0f))
        {
            connP.DashStyle = DashStyle.Dot;
            g.DrawLine(connP, cx - roadHalf, cy + 24, cx + roadHalf, cy + 24);
            g.DrawLine(connP, cx + roadHalf, cy - 24, cx - roadHalf, cy - 24);
            g.DrawBezier(connP, cx - roadHalf, cy + 12, cx - 10, cy + 12, cx + 12, cy - 10, cx + 12, cy - roadHalf);
            g.DrawBezier(connP, cx + roadHalf, cy - 12, cx + 10, cy - 12, cx - 12, cy + 10, cx - 12, cy + roadHalf);
        }

        // Moving vehicle telemetry pulses flowing through EW green phase & queued on NS red phase!
        for (int v = 0; v < 5; v++)
        {
            float prog = ((t * 0.34f) + v * 0.20f) % 1.0f;
            float vx1 = (cx - armLen + 14) + prog * (armLen * 2 - 28);
            float vx2 = (cx + armLen - 14) - prog * (armLen * 2 - 28);
            using (SolidBrush vb = new SolidBrush(mint))
            {
                FillRound(g, vb, vx1 - 7, cy + 20, 14, 8, 3);
                FillRound(g, vb, vx2 - 7, cy - 28, 14, 8, 3);
            }
        }
        // Queued vehicles waiting cleanly behind NS red stop lines
        for (int q = 0; q < 2; q++)
        {
            using (SolidBrush qb = new SolidBrush(verm))
            {
                FillRound(g, qb, cx - 28, cy - roadHalf - 24 - q * 22, 8, 14, 3);
                FillRound(g, qb, cx + 20, cy + roadHalf + 10 + q * 22, 8, 14, 3);
            }
        }

        // 4 StopLine Signal Nodes + Expanding Radar Verification Rings!
        PointF[] nodes = new PointF[] {
            new PointF(cx - roadHalf - 4, cy + 24),
            new PointF(cx + roadHalf + 4, cy - 24),
            new PointF(cx - 24, cy - roadHalf - 4),
            new PointF(cx + 24, cy + roadHalf + 4)
        };
        Color[] sigCols = new Color[] { mint, mint, verm, verm };
        string[] nodeIds = new string[] { "SL_W ✓", "SL_E ✓", "SL_N ✓", "SL_S ✓" };

        for (int i = 0; i < 4; i++)
        {
            float trig = 0.70f + i * 0.35f;
            using (SolidBrush sb = new SolidBrush(sigCols[i]))
                g.FillEllipse(sb, nodes[i].X - 5, nodes[i].Y - 5, 10, 10);

            if (t > trig)
            {
                float ringP = Math.Min(1f, (t - trig) / 0.65f);
                float rad = 8f + ringP * 26f;
                int ra = (int)(200 * (1f - ringP));
                using (Pen rp = new Pen(Color.FromArgb(ra, mint), 2f))
                    g.DrawEllipse(rp, nodes[i].X - rad, nodes[i].Y - rad, rad * 2, rad * 2);

                float lx = nodes[i].X + (i % 2 == 0 ? -78 : 16);
                float ly = nodes[i].Y + (i < 2 ? 14 : -26);
                using (SolidBrush lbg = new SolidBrush(Hex(0x131829, 220)))
                    FillRound(g, lbg, lx, ly, 64, 20, 5);
                using (SolidBrush lfg = new SolidBrush(mint))
                    g.DrawString(nodeIds[i], fMonoSm, lfg, lx + 7, ly + 3);
            }
        }

        // Bottom Gate Banner: L1 STATIC PASS != L2 IDE RUN
        float gateY = stage.Bottom - 68;
        using (SolidBrush g1 = new SolidBrush(Color.FromArgb(42, mint)))
            FillRound(g, g1, stage.X + 46, gateY, 272, 42, 9);
        using (Pen p1 = new Pen(mint, 1.5f))
            DrawRound(g, p1, stage.X + 46, gateY, 272, 42, 9);
        using (SolidBrush f1 = new SolidBrush(mint))
            g.DrawString("L1 STATIC XML & REFS  ✓", fMonoBold, f1, stage.X + 66, gateY + 12);

        using (SolidBrush neq = new SolidBrush(amber))
            g.DrawString("≠", new Font("Consolas", 22f, FontStyle.Bold, GraphicsUnit.Pixel), neq, stage.X + 338, gateY + 7);

        using (SolidBrush g2 = new SolidBrush(Color.FromArgb(36, amber)))
            FillRound(g, g2, stage.X + 378, gateY, 286, 42, 9);
        using (Pen p2 = new Pen(amber, 1.5f)) { p2.DashStyle = DashStyle.Dash; DrawRound(g, p2, stage.X + 378, gateY, 286, 42, 9); }
        using (SolidBrush f2 = new SolidBrush(amber))
            g.DrawString("L2 ANYLOGIC 8.9 IDE RUN", fMonoBold, f2, stage.X + 398, gateY + 12);
    }
}
"@

Add-Type -TypeDefinition $csharp -ReferencedAssemblies System.Drawing

$rawIllus = "C:\Users\yang\.gemini\antigravity\brain\c5fe13ba-0d8f-4e57-9dd5-0ac1d94a177f\atelier_illustration_1798817284638.jpg"
$dstIllus = Join-Path $PSScriptRoot "..\media\atelier-illustration.png"
if (Test-Path $rawIllus) {
    [QuodlibetGifRenderer]::CropIllustration($rawIllus, $dstIllus)
    Write-Output "Cropped illustration -> $dstIllus"
}

[QuodlibetGifRenderer]::RenderAllFrames($TempDir)
Write-Output "Rendered 216 HD frames to $TempDir"

$ffmpeg = "C:\Users\yang\AppData\Local\Microsoft\WinGet\Packages\Gyan.FFmpeg_Microsoft.Winget.Source_8wekyb3d8bbwe\ffmpeg-9.1-full_build\bin\ffmpeg.exe"
$palette = Join-Path $TempDir "palette.png"
$pattern = Join-Path $TempDir "frame_%04d.png"

& $ffmpeg -y -hide_banner -loglevel error -framerate 20 -i $pattern -vf "scale=960:-1:flags=lanczos,palettegen=max_colors=256:stats_mode=full" $palette
& $ffmpeg -y -hide_banner -loglevel error -framerate 20 -i $pattern -i $palette -lavfi "scale=960:-1:flags=lanczos[x];[x][1:v]paletteuse=dither=bayer:bayer_scale=4:diff_mode=rectangle" -loop 0 $OutGif

Remove-Item -Path $TempDir -Recurse -Force -ErrorAction SilentlyContinue
Get-Item $OutGif, $dstIllus | Select-Object FullName, Length
