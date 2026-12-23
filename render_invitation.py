import os
import subprocess
from pathlib import Path
from PIL import Image

PROJ = Path(r"C:\Users\SHAHD\.gemini\antigravity\scratch\osama-hana-invitation")
ASSETS = PROJ / "assets"
FONTS = ASSETS / "fonts"
CHROME = r"C:\Program Files\Google\Chrome\Application\chrome.exe"

def make_html(mode: str = "full") -> str:
    """
    mode:
      - 'full': full static invitation card (background + couple + all typography & icons)
      - 'header': transparent RGBA overlay of 'YOU ARE INVITED TO / THE ENGAGEMENT OF'
      - 'names': transparent RGBA overlay of 'OSAMA / --- & --- / HANA'
      - 'subtitle': transparent RGBA overlay of 'OUR LOVE STORY JUST GOT A NEW CHAPTER ♥'
      - 'details': transparent RGBA overlay of Calendar | Clock | Pin row
      - 'joinus': transparent RGBA overlay of '----- Join us -----'
    """
    bg_uri = (ASSETS / "card_base_notext.png").as_uri()
    cinzel_uri = (FONTS / "Cinzel-Regular.ttf").as_uri()
    cormorant_uri = (FONTS / "CormorantGaramond-Regular.ttf").as_uri()
    cormorant_it_uri = (FONTS / "CormorantGaramond-Italic.ttf").as_uri()
    vibes_uri = (FONTS / "GreatVibes-Regular.ttf").as_uri()
    playfair_uri = (FONTS / "PlayfairDisplay-Regular.ttf").as_uri()

    show_bg = (mode == "full")
    show_header = mode in ("full", "header")
    show_names = mode in ("full", "names")
    show_subtitle = mode in ("full", "subtitle")
    show_details = mode in ("full", "details")
    show_joinus = mode in ("full", "joinus")

    bg_css = f"background: url('{bg_uri}') no-repeat center center / 1080px 1920px;" if show_bg else "background: transparent;"

    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<style>
  @font-face {{
    font-family: 'CinzelCustom';
    src: url('{cinzel_uri}') format('truetype');
    font-weight: 100 900;
  }}
  @font-face {{
    font-family: 'CormorantCustom';
    src: url('{cormorant_uri}') format('truetype');
    font-weight: 100 900;
  }}
  @font-face {{
    font-family: 'CormorantItalicCustom';
    src: url('{cormorant_it_uri}') format('truetype');
    font-style: italic;
  }}
  @font-face {{
    font-family: 'GreatVibesCustom';
    src: url('{vibes_uri}') format('truetype');
  }}
  @font-face {{
    font-family: 'PlayfairCustom';
    src: url('{playfair_uri}') format('truetype');
    font-weight: 100 900;
  }}

  * {{
    box-sizing: border-box;
    margin: 0;
    padding: 0;
  }}

  html, body {{
    width: 1080px;
    height: 1920px;
    overflow: hidden;
    background: transparent;
    -webkit-font-smoothing: antialiased;
    text-rendering: geometricPrecision;
  }}

  .canvas {{
    position: relative;
    width: 1080px;
    height: 1920px;
    {bg_css}
    color: #FAF3EE;
  }}

  /* Top Pre-header */
  .header-block {{
    position: absolute;
    top: 194px;
    left: 0;
    width: 1080px;
    text-align: center;
    opacity: {1 if show_header else 0};
  }}
  .invite-line {{
    font-family: 'CormorantCustom', serif;
    font-weight: 600;
    font-size: 26px;
    letter-spacing: 5.2px;
    line-height: 1.42;
    color: #F4EAE4;
    text-transform: uppercase;
    text-shadow: 0 2px 12px rgba(20, 2, 4, 0.55);
  }}

  /* Couple Names */
  .names-block {{
    position: absolute;
    top: 280px;
    left: 0;
    width: 1080px;
    text-align: center;
    opacity: {1 if show_names else 0};
  }}
  .couple-name {{
    font-family: 'CinzelCustom', 'CormorantCustom', serif;
    font-weight: 500;
    font-size: 86px;
    letter-spacing: 7px;
    line-height: 1.04;
    color: #FFF9F5;
    text-transform: uppercase;
    text-shadow: 0 4px 18px rgba(18, 1, 3, 0.62);
  }}
  .amp-row {{
    display: flex;
    align-items: center;
    justify-content: center;
    gap: 26px;
    margin: 5px 0 7px 0;
  }}
  .amp-line {{
    width: 145px;
    height: 1.6px;
    background: linear-gradient(90deg, rgba(250,243,238,0.08) 0%, rgba(250,243,238,0.78) 50%, rgba(250,243,238,0.88) 100%);
  }}
  .amp-line.right {{
    background: linear-gradient(90deg, rgba(250,243,238,0.88) 0%, rgba(250,243,238,0.78) 50%, rgba(250,243,238,0.08) 100%);
  }}
  .amp-char {{
    font-family: 'CormorantCustom', serif;
    font-weight: 500;
    font-size: 54px;
    line-height: 1;
    color: #F7EDE7;
    text-shadow: 0 2px 10px rgba(18, 1, 3, 0.55);
  }}

  /* Subtitle */
  .subtitle-block {{
    position: absolute;
    top: 530px;
    left: 0;
    width: 1080px;
    text-align: center;
    opacity: {1 if show_subtitle else 0};
  }}
  .subtitle-text {{
    font-family: 'CormorantCustom', serif;
    font-weight: 600;
    font-size: 22.5px;
    letter-spacing: 3.2px;
    color: #F3E7E0;
    text-transform: uppercase;
    text-shadow: 0 2px 10px rgba(18, 1, 3, 0.6);
    display: inline-flex;
    align-items: center;
    gap: 10px;
  }}

  /* Bottom Event Details Row */
  .details-block {{
    position: absolute;
    top: 1474px;
    left: 175px;
    width: 730px;
    display: flex;
    align-items: stretch;
    justify-content: center;
    opacity: {1 if show_details else 0};
  }}
  .detail-col {{
    flex: 1;
    display: flex;
    flex-direction: column;
    align-items: center;
    justify-content: flex-start;
    padding: 4px 8px;
    text-align: center;
  }}
  .detail-icon {{
    width: 48px;
    height: 48px;
    margin-bottom: 12px;
    display: flex;
    align-items: center;
    justify-content: center;
    filter: drop-shadow(0 2px 8px rgba(15, 1, 3, 0.5));
  }}
  .detail-text {{
    font-family: 'CormorantCustom', serif;
    font-weight: 600;
    font-variant-numeric: lining-nums tabular-nums;
    font-size: 29.5px;
    line-height: 1.2;
    letter-spacing: 0.5px;
    color: #FAF2EC;
    white-space: nowrap;
    text-shadow: 0 2px 10px rgba(15, 1, 3, 0.65);
  }}
  .detail-sub {{
    font-family: 'CormorantCustom', serif;
    font-weight: 600;
    font-variant-numeric: lining-nums tabular-nums;
    font-size: 28.5px;
    line-height: 1.2;
    letter-spacing: 1.4px;
    color: #FAF2EC;
    margin-top: 2px;
    text-shadow: 0 2px 10px rgba(15, 1, 3, 0.65);
  }}
  .v-divider {{
    width: 1.6px;
    height: 112px;
    align-self: center;
    background: linear-gradient(180deg, rgba(250,242,236,0.12) 0%, rgba(250,242,236,0.68) 50%, rgba(250,242,236,0.12) 100%);
  }}

  /* Join us script footer */
  .joinus-block {{
    position: absolute;
    top: 1646px;
    left: 0;
    width: 1080px;
    display: flex;
    align-items: center;
    justify-content: center;
    gap: 22px;
    opacity: {1 if show_joinus else 0};
  }}
  .join-line {{
    width: 112px;
    height: 1.6px;
    background: linear-gradient(90deg, rgba(250,243,238,0.08) 0%, rgba(250,243,238,0.78) 100%);
  }}
  .join-line.right {{
    background: linear-gradient(90deg, rgba(250,243,238,0.78) 0%, rgba(250,243,238,0.08) 100%);
  }}
  .join-script {{
    font-family: 'GreatVibesCustom', cursive;
    font-size: 66px;
    line-height: 1;
    color: #FFF8F4;
    text-shadow: 0 3px 14px rgba(15, 1, 3, 0.68);
    padding: 0 4px;
  }}
</style>
</head>
<body>
  <div class="canvas">
    <!-- Pre-header -->
    <div class="header-block">
      <div class="invite-line">YOU ARE INVITED TO</div>
      <div class="invite-line">THE ENGAGEMENT OF</div>
    </div>

    <!-- Names -->
    <div class="names-block">
      <div class="couple-name">OSAMA</div>
      <div class="amp-row">
        <div class="amp-line"></div>
        <div class="amp-char">&amp;</div>
        <div class="amp-line right"></div>
      </div>
      <div class="couple-name">HANA</div>
    </div>

    <!-- Subtitle -->
    <div class="subtitle-block">
      <div class="subtitle-text">
        <span>OUR LOVE STORY JUST GOT A NEW CHAPTER</span>
        <svg width="20" height="20" viewBox="0 0 24 24" fill="#FAF3EE" style="margin-top:-2px;">
          <path d="M12 21.35l-1.45-1.32C5.4 15.36 2 12.28 2 8.5 2 5.42 4.42 3 7.5 3c1.74 0 3.41.81 4.5 2.09C13.09 3.81 14.76 3 16.5 3 19.58 3 22 5.42 22 8.5c0 3.78-3.4 6.86-8.55 11.54L12 21.35z"/>
        </svg>
      </div>
    </div>

    <!-- Event Details -->
    <div class="details-block">
      <!-- Date -->
      <div class="detail-col">
        <div class="detail-icon">
          <svg width="46" height="46" viewBox="0 0 48 48" fill="none" stroke="#E29EA5" stroke-width="2.3" stroke-linecap="round" stroke-linejoin="round">
            <rect x="7" y="10" width="34" height="31" rx="5"/>
            <line x1="16" y1="6" x2="16" y2="14"/>
            <line x1="32" y1="6" x2="32" y2="14"/>
            <line x1="7" y1="19" x2="41" y2="19"/>
            <circle cx="16" cy="26" r="1.5" fill="#E29EA5" stroke="none"/>
            <circle cx="24" cy="26" r="1.5" fill="#E29EA5" stroke="none"/>
            <circle cx="32" cy="26" r="1.5" fill="#E29EA5" stroke="none"/>
            <circle cx="16" cy="33" r="1.5" fill="#E29EA5" stroke="none"/>
            <circle cx="24" cy="33" r="1.5" fill="#E29EA5" stroke="none"/>
            <path d="M32 34.8c-1.8-1.5-3.2-2.7-3.2-4.1 0-1.1.8-1.9 1.8-1.9.6 0 1.1.3 1.4.8.3-.5.8-.8 1.4-.8 1 0 1.8.8 1.8 1.9 0 1.4-1.4 2.6-3.2 4.1z" fill="#FAF2EC" stroke="none"/>
          </svg>
        </div>
        <div class="detail-text">26 November</div>
        <div class="detail-sub">2026</div>
      </div>

      <div class="v-divider"></div>

      <!-- Time (Clock hands set accurately to 05:00!) -->
      <div class="detail-col">
        <div class="detail-icon">
          <svg width="46" height="46" viewBox="0 0 48 48" fill="none" stroke="#E29EA5" stroke-width="2.3" stroke-linecap="round" stroke-linejoin="round">
            <circle cx="24" cy="24" r="17"/>
            <circle cx="24" cy="24" r="1.8" fill="#FAF2EC" stroke="none"/>
            <!-- Minute hand at 12, Hour hand at 5 -->
            <line x1="24" y1="24" x2="24" y2="13"/>
            <line x1="24" y1="24" x2="29.5" y2="32.5"/>
          </svg>
        </div>
        <div class="detail-text" style="margin-top: 12px;">At 05:00 pm</div>
      </div>

      <div class="v-divider"></div>

      <!-- Venue -->
      <div class="detail-col">
        <div class="detail-icon">
          <svg width="46" height="46" viewBox="0 0 48 48" fill="none" stroke="#E29EA5" stroke-width="2.3" stroke-linecap="round" stroke-linejoin="round">
            <path d="M24 39s12-10.6 12-19.5C36 12.6 30.6 7 24 7S12 12.6 12 19.5C12 28.4 24 39 24 39z"/>
            <circle cx="24" cy="19.5" r="4.5"/>
            <ellipse cx="24" cy="40.5" rx="8.5" ry="2.5"/>
          </svg>
        </div>
        <div class="detail-text" style="margin-top: 12px;">At Pyramisa Hall</div>
      </div>
    </div>

    <!-- Join us -->
    <div class="joinus-block">
      <div class="join-line"></div>
      <div class="join-script">Join us</div>
      <div class="join-line right"></div>
    </div>
  </div>
</body>
</html>
"""

def render_mode(mode: str, out_png: Path):
    html_path = ASSETS / f"render_{mode}.html"
    html_path.write_text(make_html(mode), encoding="utf-8")
    raw_png = ASSETS / f"raw_{mode}.png"
    cmd = [
        CHROME,
        "--headless=new",
        "--disable-gpu",
        "--hide-scrollbars",
        "--force-device-scale-factor=2",
        "--window-size=1080,1920",
        "--default-background-color=00000000",
        f"--screenshot={raw_png}",
        html_path.as_uri(),
    ]
    subprocess.run(cmd, check=True, capture_output=True)
    im = Image.open(raw_png)
    if im.size != (1080, 1920):
        im = im.resize((1080, 1920), Image.Resampling.LANCZOS)
    im.save(out_png)
    print(f"Rendered {mode} -> {out_png} ({im.mode}, {im.size})")

def main():
    render_mode("full", PROJ / "Osama_and_Hana_Engagement_Invitation.png")
    for layer in ["header", "names", "subtitle", "details", "joinus"]:
        render_mode(layer, ASSETS / f"layer_{layer}.png")

if __name__ == "__main__":
    main()
