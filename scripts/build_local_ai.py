#!/usr/bin/env python3
"""Rebuild /local-ai/ guide pages into the conversion layout (quick pick, compare table,
sticky CTA, video, trust box). Idempotent: reads the <article> body from each guide."""
import json, re, html, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from yt_video import yt_embed, video_ld
from kofi import KOFI_NAV, KOFI_BLOCK, KOFI_FOOTER_INNER, KOFI_BTN_SM
ROOT = Path(__file__).resolve().parent.parent
TAG = "wethepeoplepr-20"
REL = 'target="_blank" rel="nofollow sponsored noopener"'
def amz(q):
    # "dp:ASIN" links straight to one confirmed Amazon listing; anything else is a search.
    if q.startswith("dp:"): return f"https://www.amazon.com/dp/{q[3:]}?tag={TAG}"
    return f"https://www.amazon.com/s?k={q.replace(' ','+')}&amp;tag={TAG}"
def btn(q, label="Check price on Amazon", cls="btn"): return f'<a class="{cls}" href="{amz(q)}" {REL}>{label}</a>'

# ---------------------------------------------------------------------------
# Newegg links for the 5 AMD picks. This dict is the ONE place to edit when the
# Rakuten Affiliate approval comes through: swap each URL for its Rakuten deep
# link and rebuild. Keys are the Amazon ASIN of the matching Amazon pick, so a
# Newegg link is added right after every Amazon link for that card.
# Plain canonical newegg.com product URLs, no tracking parameters.
# ---------------------------------------------------------------------------
NEWEGG_AMD = {
 "B0F9LN5VZ6": "https://www.newegg.com/sapphire-tech-pulse-11350-03-20g-radeon-rx-9060-xt-16gb-graphics-card-double-fans/p/N82E16814202457",   # RX 9060 XT 16GB
 "B0DTHN37BP": "https://www.newegg.com/asus-prime-rx9070-o16g-radeon-rx-9070-16gb-graphics-card-triple-fans/p/N82E16814126748",                # RX 9070 16GB
 "B0DW4FRCQR": "https://www.newegg.com/xfx-swift-rx-9070xt-triple-fan-gaming-edition-radeon-rx-9070-xt-16gb-graphics-card-triple-fans/p/N82E16814150925",  # RX 9070 XT 16GB
 "B0BNLSDRKB": "https://www.newegg.com/sapphire-tech-pulse-11323-98-90g-radeon-rx-7900-xt-20gb-graphics-card-triple-fans/p/N82E16814202482R",   # RX 7900 XT 20GB
 "B0BNLSW23M": "https://www.newegg.com/xfx-speedster-merc310-rx-79xmercb9-radeon-rx-7900-xtx-24gb-graphics-card-triple-fans/p/N82E16814150878",  # RX 7900 XTX 24GB
}
NEWEGG_PAGES = ("amd-gpu-for-local-ai.html", "best-budget-gpu-for-ollama.html")
_AMZ_A = re.compile(r'<a\b[^>]*href="https://www\.amazon\.com/dp/([A-Z0-9]{10})\?tag=[^"]*"[^>]*>.*?</a>', re.S)
_NE_AFTER = re.compile(r'\s*(?:&middot;|&#183;)?\s*(<a\b[^>]*data-ne="1"[^>]*>.*?</a>)', re.S)

def _newegg_after(m):
    asin = m.group(1)
    url = NEWEGG_AMD.get(asin)
    if not url: return m.group(0)
    a = m.group(0)
    cls = re.search(r'class="([^"]*)"', a)
    btn_cls = cls and "btn" in cls.group(1).split()
    if btn_cls:
        c = cls.group(1).replace(" ghost", "") + " ghost"
        link = f'<a class="{c}" href="{url}" {REL} data-ne="1">Newegg</a>'
        sep = " "
    else:
        link = f'<a href="{url}" {REL} data-ne="1">Newegg &rarr;</a>'
        sep = " &middot; "
    return a + sep + link

def add_newegg(doc):
    """Idempotent: drop previously injected Newegg links, then add one after each
    Amazon link for an AMD pick, using the current NEWEGG_AMD URLs."""
    doc = _NE_AFTER.sub(lambda m: "", doc)
    return _AMZ_A.sub(_newegg_after, doc)

GUIDES = {
 "best-budget-gpu-for-ollama.html": dict(
  title="Best Budget GPU for Ollama (2026): RTX 3060 12GB vs 16GB vs 3090",
  seo="Best Budget GPU for Ollama (2026)",
  desc="Best budget GPU for Ollama on a Windows PC: RTX 3060 12GB, RTX 5060 Ti 16GB, RTX 4060 Ti 16GB and a used RTX 3090 compared by VRAM and models.",
  short="Best budget GPU for Ollama", cat="Hardware",
  top_cta=("Best value pick: the RTX 3060 12GB runs 8B to 14B models fully on the card.","RTX 3060 12GB graphics card"),
  yt=140, picks=[("Best value","NVIDIA RTX 3060 12GB","Cheapest card that runs 8B to 14B models fully on GPU.","RTX 3060 12GB graphics card"),
         ("Best new card","NVIDIA RTX 5060 Ti 16GB","16GB of fast memory. Fits 14B and 20B models.","RTX 5060 Ti 16GB graphics card"),
         ("Big models","NVIDIA RTX 3090 24GB","24GB VRAM for 30B class models. Needs a 750W+ PSU.","RTX 3090 24GB graphics card")],
  cols=["Card","VRAM","Runs well","Power"],
  rows=[("RTX 3060 12GB","12GB","8B to 14B","170W","RTX 3060 12GB graphics card"),
        ("RTX 5060 Ti 16GB","16GB","14B to 20B","180W","RTX 5060 Ti 16GB graphics card"),
        ("RTX 4060 Ti 16GB","16GB","14B to 20B (slower)","165W","RTX 4060 Ti 16GB graphics card"),
        ("RTX 3090 24GB (used)","24GB","30B to 32B","350W","RTX 3090 24GB graphics card")],
  video="best-budget-gpu-for-ollama", vcap="40 second version: which GPU to buy for local AI, and the one mistake to avoid."),
 "best-mini-pc-for-local-ai.html": dict(
  title="Best Mini PC for Local AI and Ollama (2026): 3 Picks Compared",
  seo="Best Mini PC for Local AI and Ollama (2026)",
  desc="Best mini PC for running Ollama and local AI at home: Beelink SER8, GMKtec EVO-X2 and Mac mini compared on memory, model size, noise and who should skip each.",
  short="Best mini PC for local AI", cat="Hardware",
  picks=[("Best value","Beelink SER8 (Ryzen 7 8845HS)","Upgradeable DDR5. Runs 7B to 14B models quietly 24/7.","Beelink SER8 8845HS mini PC"),
         ("Big models","GMKtec EVO-X2 (Ryzen AI Max+ 395)","Up to 128GB unified memory for 30B to 70B models.","GMKtec EVO-X2 Ryzen AI Max+ 395 128GB"),
         ("Quietest","Apple Mac mini","Easy, silent, strong unified memory. Not Windows.","Mac mini M6 32GB")],
  cols=["Mini PC","Memory","Best for","OS"],
  rows=[("Beelink SER8","Upgradeable DDR5","7B to 14B, budget","Windows","Beelink SER8 8845HS mini PC"),
        ("GMKtec EVO-X2","Up to 128GB unified","30B to 70B","Windows","GMKtec EVO-X2 Ryzen AI Max+ 395 128GB"),
        ("Mac mini","Unified, pick 32GB+","Quiet desk setup","macOS","Mac mini M6 32GB")],
  video="best-mini-pc-for-local-ai", vcap="40 second version: what to look for in a mini PC for local AI."),
 "how-much-ram-vram-for-ollama.html": dict(
  title="How Much RAM and VRAM for Ollama? Model Size Chart (2026)",
  seo="How Much RAM and VRAM for Ollama? (2026 Chart)",
  desc="How much RAM and VRAM you need for Ollama models from 4B to 70B, with a simple size chart, the 0.6GB per billion rule and the cheapest upgrade for a Windows PC.",
  short="How much RAM and VRAM for Ollama", cat="Guide",
  top_cta=("Cheapest upgrade for a 16GB laptop or mini PC: a 32GB DDR5 SO-DIMM kit.","32GB DDR5 SODIMM kit 2x16GB"),
  yt=41, picks=[("Cheapest upgrade","32GB DDR5 SO-DIMM kit","For laptops and mini PCs with 16GB. Unlocks 14B models.","32GB DDR5 SODIMM kit 2x16GB"),
         ("Desktop DDR5","32GB DDR5 desktop kit (2x16GB)","Newer desktops. Check your board's QVL.","32GB DDR5 desktop RAM kit 2x16GB"),
         ("Older desktop","32GB DDR4 3200 kit (2x16GB)","Most 2017 to 2022 desktops. Cheap and effective.","32GB DDR4 3200 desktop RAM kit 2x16GB")],
  cols=["Your memory","Model size","Example","Upgrade"],
  rows=[("16GB","7B to 8B","llama3.1:8b","32GB kit","32GB RAM kit"),
        ("32GB","14B, efficient 20B to 30B","qwen3:14b","GPU with 12GB+","RTX 3060 12GB graphics card"),
        ("12GB VRAM","8B to 14B on GPU","qwen3:14b","16GB GPU","RTX 5060 Ti 16GB graphics card"),
        ("24GB VRAM","30B to 32B on GPU","qwen3:30b","Used RTX 3090","RTX 3090 24GB graphics card")],
  video="how-much-ram-vram-for-ollama", vcap="40 second version: how much memory your AI model really needs."),
 "best-ollama-models-16gb-ram.html": dict(
  title="Best Ollama Models for 16GB RAM on Windows (and When to Upgrade)",
  seo="Best Ollama Models for 16GB RAM PCs (2026 Picks)",
  desc="Which Ollama models run well on a 16GB RAM Windows PC: 7B to 8B daily drivers, coding picks, what to skip, and the cheapest upgrades when you outgrow it.",
  short="Best Ollama models for 16GB RAM", cat="Models",
  picks=[("Best upgrade","32GB RAM kit (DDR4 or DDR5)","Cheapest jump from 8B to 14B models. Match your PC type below.","32GB DDR5 desktop RAM kit 2x16GB"),
         ("Faster loads","1TB NVMe SSD","Models are big. Fast storage loads them quicker.","1TB NVMe SSD"),
         ("Real speed","RTX 3060 12GB","Moves 8B models onto the GPU for fast replies.","RTX 3060 12GB graphics card")],
  cols=["Upgrade","Why","Effect"],
  rows=[("32GB RAM kit","More room for models","14B models usable","32GB RAM kit"),
        ("1TB NVMe SSD","Space plus fast loading","Keep many models","1TB NVMe SSD"),
        ("RTX 3060 12GB","12GB VRAM","Much faster replies","RTX 3060 12GB graphics card")]),
 "budget-ai-pc-under-1000.html": dict(
  title="Budget AI PC Under $1,000 for Ollama: Build, Buy or Upgrade",
  seo="Budget AI PC Under $1,000 for Ollama",
  desc="Three ways to get a budget AI PC under $1,000 for local chat and coding help: buy a 32GB mini PC, upgrade the PC you own, or add a used 12GB GPU.",
  short="Budget AI PC under $1,000", cat="Hardware",
  yt=233, picks=[("Easiest","Mini PC with 32GB RAM","Plug in, install Ollama, done. Quiet and low power.","mini PC 32GB RAM"),
         ("Cheapest","Upgrade to 32GB RAM","Best value if your PC is under 6 years old. Check DDR4 or DDR5 below.","32GB DDR4 3200 desktop RAM kit 2x16GB"),
         ("Fastest","Add an RTX 3060 12GB","Fast replies on 8B to 14B models.","RTX 3060 12GB graphics card")],
  cols=["Path","What you buy","Good for"],
  rows=[("1. Mini PC","32GB mini PC","Quiet daily chat","mini PC 32GB RAM"),
        ("2. Upgrade","32GB RAM + 1TB NVMe","Best value","32GB RAM kit"),
        ("3. Tower + GPU","12GB GPU","Speed on 8B to 14B","RTX 3060 12GB graphics card")]),
 "install-ollama-open-webui-windows.html": dict(
  title="Install Ollama and Open WebUI on Windows (Step by Step + Fixes)",
  seo="Install Ollama + Open WebUI on Windows",
  desc="Step by step: install Ollama and Open WebUI on Windows 10 or 11, plus fixes for port conflicts, firewall, GPU drivers and Windows Defender.",
  short="Install Ollama + Open WebUI on Windows", cat="Setup",
  picks=[("Most useful","32GB RAM kit","Stops slowdowns when the model and browser share memory.","32GB RAM kit"),
         ("Storage","1TB NVMe SSD","Model files add up fast. Keep them on fast storage.","1TB NVMe SSD"),
         ("Speed","RTX 3060 12GB","Ollama uses NVIDIA GPUs automatically.","RTX 3060 12GB graphics card")],
  cols=["Part","Why it helps install day","Get it"],
  rows=[("32GB RAM kit","Room for model plus Open WebUI","","32GB RAM kit"),
        ("1TB NVMe SSD","Space for several models","","1TB NVMe SSD"),
        ("RTX 3060 12GB","GPU acceleration","","RTX 3060 12GB graphics card")]),
"local-ai-vs-cloud-ai-cost.html": dict(
  title="Local AI vs Cloud AI Cost (2026): Break-Even Calculator vs ChatGPT, Claude, Gemini and Grok",
  seo="Local AI vs Cloud AI Cost: Break-Even Calculator",
  desc="Is local AI worth it? ChatGPT, Claude, Gemini and SuperGrok plans vs a one-time GPU upgrade, plus electricity cost and a break-even calculator.",
  short="Is local AI worth it? Cost vs cloud", crumb="Local AI vs cloud AI cost", cat="Cost",
  yt=0, picks=[("Best payback","NVIDIA RTX 3060 12GB","Cheapest card that runs 8B to 14B models fast. Breaks even fastest.","RTX 3060 12GB graphics card"),
         ("More headroom","NVIDIA RTX 5060 Ti 16GB","16GB for 14B to 20B models. Longer payback, more capable.","RTX 5060 Ti 16GB graphics card"),
         ("Cheapest start","32GB RAM kit","Run 14B models slowly on the PC you own for very little.","32GB RAM kit")],
  cols=["Hardware path","One-time cost","Runs well"],
  rows=[("RTX 3060 12GB upgrade","Check price","8B to 14B fast","RTX 3060 12GB graphics card"),
        ("RTX 5060 Ti 16GB upgrade","Check price","14B to 20B fast","RTX 5060 Ti 16GB graphics card"),
        ("32GB RAM only","Check price","14B, slow","32GB RAM kit")]),
 "small-business-ai-server.html": dict(title="Private AI for Small Business: One Server, Every Desk",
 seo="Private AI for Small Business: One Server, Every Desk",
 desc="Run private AI for your whole office on one local server. No per-seat fees, data stays in the building. GPU VRAM tiers, Ollama plus Open WebUI setup and security basics.",
 short="Private AI for small business", crumb="Private AI for small business", cat="Business", keep_suffix=True,
 picks=[("Starter","NVIDIA RTX 3060 12GB","1 to 4 light users on 8B to 14B models.","RTX 3060 12GB graphics card"),
  ("Best for most offices","NVIDIA RTX 5060 Ti 16GB","5 to 10 users on 14B to 20B models.","RTX 5060 Ti 16GB graphics card"),
  ("Power office","NVIDIA RTX 3090 24GB","10+ users or smarter 30B class models. Needs a 750W+ PSU.","RTX 3090 24GB graphics card")],
 cols=["Tier","VRAM","Office size","Runs well"],
 rows=[("Starter","12GB","1 to 4 users","8B to 14B","RTX 3060 12GB graphics card"),
  ("Sweet spot","16GB","5 to 10 users","14B to 20B","RTX 5060 Ti 16GB graphics card"),
  ("Power","24GB","10+ users","30B to 32B","RTX 3090 24GB graphics card"),
  ("Server RAM","32GB to 64GB","Any","Room for models and apps","64GB DDR5 desktop RAM kit 2x32GB"),
  ("Battery backup","UPS","Any","Rides out power flickers","UPS battery backup 1500VA")]),
 "mac-mini-m6-ollama-which-config.html": dict(
  title="Mac mini M6 for Ollama: 16GB, 24GB or 32GB? Which Config to Buy",
  seo="Mac mini M6 for Ollama: 16GB, 24GB or 32GB?",
  desc="Mac mini M6 for Ollama: which memory to buy, 16GB, 24GB or 32GB. What models each config runs, why 16GB is a trap, and when the M5 Pro 64GB makes sense.",
  short="Mac mini M6 for Ollama: which config", cat="Hardware",
  picks=[("Best for most","Mac mini M6, 24GB","Runs 8B to 14B models with room to spare. Faster 170GB/s memory.","Mac mini M6 24GB"),
         ("Best M6 for AI","Mac mini M6, 32GB","Fits gemma3:27b, qwen3:30b and gpt-oss:20b.","Mac mini M6 32GB"),
         ("70B models","Mac mini M5 Pro, 64GB","The only Mac mini that runs llama3.3:70b comfortably.","Mac mini M5 Pro 64GB")],
  cols=["Config","Bandwidth","Runs well","Verdict"],
  rows=[("M6 16GB","153GB/s","7B to 8B","Skip for AI","Mac mini M6 16GB"),
        ("M6 24GB","170GB/s","8B to 14B, gpt-oss:20b tight","Best for most","Mac mini M6 24GB"),
        ("M6 32GB","170GB/s","20B to 32B","Best M6 for AI","Mac mini M6 32GB"),
        ("M5 Pro 64GB","307GB/s","Up to 70B","70B on a desk","Mac mini M5 Pro 64GB"),
        ("External SSD","Thunderbolt","Model library storage","Base 256GB fix","Thunderbolt external SSD 2TB")]),
 "how-much-vram-for-llama-3-70b.html": dict(
  title="How Much VRAM for Llama 3.3 70B? Q4 vs Q8 vs FP16 Memory Chart",
  seo="How Much VRAM for Llama 3.3 70B? Q4 vs Q8 vs FP16",
  desc="How much VRAM Llama 3 and Llama 3.3 70B need in Ollama: 43GB at Q4, 75GB at Q8, 141GB at FP16, plus context memory and which NVIDIA GPU setups fit.",
  short="How much VRAM for Llama 3.3 70B", cat="Models",
  picks=[("Best for most","Two NVIDIA RTX 3090 24GB cards","48GB total. Runs the 43GB 4-bit llama3.3:70b fully on GPU with room for normal context.","RTX 3090 24GB graphics card"),
         ("One card, no split","NVIDIA RTX PRO 6000 Blackwell 96GB","96GB on one card. Even the 75GB 8-bit version fits.","NVIDIA RTX PRO 6000 Blackwell 96GB"),
         ("Cheapest way to try","64GB DDR5 RAM kit (2x32GB)","Lets a single 24GB card run 70B with the rest in system RAM. Slow, but it works.","64GB DDR5 desktop RAM kit 2x32GB")],
  cols=["Setup","VRAM","Default 4-bit (43GB)","Verdict"],
  rows=[("RTX 5060 Ti 16GB","16GB","Mostly in system RAM","Run 8B to 14B instead","RTX 5060 Ti 16GB graphics card"),
        ("RTX 3090 or RTX 4090","24GB","Splits GPU and RAM","Works, slow","RTX 4090 24GB graphics card"),
        ("RTX 5090","32GB","Splits GPU and RAM","Close, still splits","RTX 5090 32GB graphics card"),
        ("Two RTX 3090s","48GB","Fully on GPU","Best for most","RTX 3090 24GB graphics card"),
        ("RTX PRO 6000 Blackwell","96GB","Fully on GPU, even 8-bit","One card, no split","NVIDIA RTX PRO 6000 Blackwell 96GB"),
        ("64GB system RAM","Any 24GB card","Holds the overflow","Cheapest try","64GB DDR5 desktop RAM kit 2x32GB")]),
 "gmktec-evo-x2-local-llm.html": dict(
  title="GMKtec EVO-X2 for Local LLM and Ollama (Ryzen AI Max+ 395)",
  seo="GMKtec EVO-X2 for Local LLM / Ollama (2026)",
  desc="GMKtec EVO-X2 for Ollama: Ryzen AI Max+ 395, 64/96/128GB LPDDR5X, 256GB/s bandwidth, iGPU vs discrete GPU, thermals, OS, and who should skip it.",
  short="GMKtec EVO-X2 for local LLM", cat="Hardware",
  picks=[("Best for big models","GMKtec EVO-X2 128GB","128GB soldered LPDDR5X. Fits 70B-class models one box cannot upgrade later.","GMKtec EVO-X2 Ryzen AI Max+ 395 128GB"),
         ("Cheaper daily driver","Beelink SER8 (upgradeable DDR5)","32GB to 64GB you can upgrade. Better for 8B to 14B than buying Strix Halo.","Beelink SER8 8845HS mini PC"),
         ("Quiet Mac path","Mac mini M5 Pro 64GB","Unified memory for 70B without a Windows mini PC. See the Mac mini guide.","Mac mini M5 Pro 64GB")],
  cols=["Config","Memory","Best for","Verdict"],
  rows=[("EVO-X2 64GB","64GB LPDDR5X soldered","14B to 32B","Skip if you want 70B","GMKtec EVO-X2 Ryzen AI Max+ 395 64GB"),
        ("EVO-X2 96GB","96GB LPDDR5X soldered","32B plus headroom","Middle SKU","GMKtec EVO-X2 Ryzen AI Max+ 395 96GB"),
        ("EVO-X2 128GB","128GB LPDDR5X (up to 96GB iGPU)","70B and large MoE","Buy this config","GMKtec EVO-X2 Ryzen AI Max+ 395 128GB"),
        ("Beelink SER8","Upgradeable DDR5","7B to 14B, budget","Value daily box","Beelink SER8 8845HS mini PC"),
        ("Mac mini M5 Pro 64GB","64GB unified","70B, quiet desk","Quiet alternative","Mac mini M5 Pro 64GB"),
        ("Desktop + RTX 3090","24GB VRAM (+ RAM spill)","Fast 8B to 32B","Speed over capacity","RTX 3090 24GB graphics card")]),
 "old-pc-8gb-ram-lfm3-ollama.html": dict(
  title="Run AI on an Old PC With 8GB RAM: LFM3 in Ollama (2026)",
  seo="Run AI on an Old 8GB PC With LFM3 in Ollama",
  desc="Run a useful AI on an old PC with 8GB RAM and no big graphics card: LFM3 1.7B in Ollama, what it does well, its limits, and small backup models.",
  short="Old 8GB PC: LFM3 in Ollama", crumb="AI on an old 8GB PC with LFM3", cat="Models",
  top_cta=("Cheapest upgrade for an 8GB desktop: a 16GB DDR4 kit (2x8GB).","16GB DDR4 3200 desktop RAM kit 2x8GB"),
  picks=[("Cheapest upgrade","16GB DDR4 desktop RAM kit (2x8GB)","Doubles an 8GB desktop so the model, Windows and your browser all fit.","16GB DDR4 3200 desktop RAM kit 2x8GB"),
         ("Laptop with slots","16GB DDR4 laptop SO-DIMM kit (2x8GB)","Same idea for laptops. Check that the RAM is not soldered first.","16GB DDR4 3200 SODIMM kit 2x8GB"),
         ("Still on a hard drive?","1TB 2.5 inch SATA SSD","Models and Windows load much faster than from a spinning drive.","1TB 2.5 inch SATA SSD")],
  cols=["Your old PC","Cheap upgrade","What it gets you"],
  rows=[("8GB desktop (DDR4)","16GB DDR4 kit (2x8GB)","Room for 7B to 8B models plus a browser","16GB DDR4 3200 desktop RAM kit 2x8GB"),
        ("8GB desktop (older DDR3)","16GB DDR3 kit (2x8GB)","Same, if the board supports 16GB","16GB DDR3 1600 desktop RAM kit 2x8GB"),
        ("8GB laptop with RAM slots","16GB DDR4 SO-DIMM kit","Same, for laptops that are not soldered","16GB DDR4 3200 SODIMM kit 2x8GB"),
        ("Boots from a hard drive","1TB SATA SSD","Faster model loading and a snappier PC","1TB 2.5 inch SATA SSD")]),
 "6gb-gpu-ai-video-real-logs.html": dict(
  title="What a 6GB Graphics Card Can and Can't Do for AI Pictures and Video (My Real Logs)",
  seo="What a 6GB GPU Can and Can't Do for AI (My Logs)",
  desc="I ran AI pictures and video on my 6GB RTX 2060. SDXL came out corrupted, ComfyUI timed out at 9 minutes, and prompts went wrong. Here is what still works.",
  short="6GB GPU for AI pictures and video", crumb="6GB GPU for AI pictures and video", cat="Guide",
  top_cta=("The 16GB card I am saving for: an RTX 5060 Ti 16GB.","RTX 5060 Ti 16GB graphics card"),
  picks=[("Best next step","NVIDIA RTX 5060 Ti 16GB","16GB is the practical sweet spot for better pictures and small video models.","RTX 5060 Ti 16GB graphics card"),
         ("Cheaper step up","NVIDIA RTX 3060 12GB","More room than 6GB. A solid card for 8B to 14B chat. Tighter for video.","RTX 3060 12GB graphics card"),
         ("More headroom","NVIDIA RTX 3090 24GB (used)","24GB for bigger models. Needs a 750W+ power supply.","RTX 3090 24GB graphics card")],
  cols=["Card","VRAM","Pictures","Video"],
  rows=[("RTX 5060 Ti 16GB","16GB","Comfortable room for better picture models","Practical sweet spot","RTX 5060 Ti 16GB graphics card"),
        ("RTX 3060 12GB","12GB","More room than 6GB","Cheaper step up, tighter for video","RTX 3060 12GB graphics card"),
        ("RTX 3090 24GB (used)","24GB","Plenty of room","More headroom, 750W+ power supply","RTX 3090 24GB graphics card")]),
 "rtx-5060-ti-16gb-vs-rtx-3060-12gb-for-ai.html": dict(
  title="RTX 5060 Ti 16GB vs RTX 3060 12GB for AI and Ollama (2026)",
  seo="RTX 5060 Ti 16GB vs RTX 3060 12GB for AI",
  desc="RTX 5060 Ti 16GB vs RTX 3060 12GB for local AI: NVIDIA specs side by side, which Ollama models fit on each card, power needs, and which one to buy.",
  short="RTX 5060 Ti 16GB vs RTX 3060 12GB", crumb="RTX 5060 Ti 16GB vs RTX 3060 12GB for AI", cat="Hardware",
  top_cta=("For 20B models on one card: the RTX 5060 Ti 16GB.","RTX 5060 Ti 16GB graphics card"),
  picks=[("Best for most","NVIDIA RTX 5060 Ti 16GB","16GB GDDR7. Runs gpt-oss:20b and 14B models fully on the card.","RTX 5060 Ti 16GB graphics card"),
         ("Tight budget","NVIDIA RTX 3060 12GB","12GB is enough for 8B to 14B models. Avoid the 8GB version.","RTX 3060 12GB graphics card"),
         ("Check this first","650W 80 Plus Gold power supply","NVIDIA lists a 600W system power supply for the 5060 Ti.","650W 80 Plus Gold ATX power supply")],
  cols=["Card","VRAM","Fits on GPU","Power"],
  rows=[("RTX 5060 Ti 16GB","16GB GDDR7","8B to 20B (gpt-oss:20b)","180W, 600W PSU","RTX 5060 Ti 16GB graphics card"),
        ("RTX 3060 12GB","12GB GDDR6","8B to 14B (qwen3:14b)","170W, 550W PSU","RTX 3060 12GB graphics card")]),
 "ollama-windows-requirements.html": dict(
  title="Ollama Windows Requirements (2026): Official Minimums + RAM",
  seo="Ollama Windows Requirements (2026)",
  desc="Official Ollama Windows requirements: Windows 10 22H2 or newer, GPU drivers and disk space, plus the RAM and GPU that actually make models useful.",
  short="Ollama Windows requirements", cat="Setup",
  top_cta=("Official floor: Windows 10 22H2 or newer. For useful chat, start at 16GB of RAM.","32GB RAM kit"),
  picks=[("Cheapest upgrade","32GB RAM kit","The usual first upgrade on a 16GB Windows PC. Unlocks 14B models.","32GB RAM kit"),
         ("Best speed","NVIDIA RTX 3060 12GB","Makes 8B to 14B replies feel fast, if the card will fit.","RTX 3060 12GB graphics card"),
         ("Room for models","1TB NVMe SSD","The app is small. Models need far more disk than the 4GB installer.","1TB NVMe SSD")],
  cols=["Need","Official or practical","What it means"],
  rows=[("Windows 10 22H2 or newer","Official","Home or Pro, including Windows 11","32GB RAM kit"),
        ("4GB disk for the app","Official","Models need much more space than the installer","1TB NVMe SSD"),
        ("16GB of RAM","Practical","Comfortable starting point for 7B to 8B models","32GB RAM kit"),
        ("12GB graphics card","Practical","Speed upgrade, if the card will fit","RTX 3060 12GB graphics card")]),
 "best-laptop-for-local-ai.html": dict(
  title="Best Laptop for Local AI and Ollama (2026)",
  seo="Best Laptop for Local AI and Ollama (2026)",
  desc="Best laptop for local AI and Ollama: start with 32GB of RAM, when an NVIDIA GPU helps, when a MacBook is quieter, and when a mini PC is the smarter buy.",
  short="Best laptop for local AI", cat="Hardware",
  top_cta=("Best Windows path: 32GB of RAM, plus an RTX card with 8GB or more if you want speed.","32GB RAM gaming laptop RTX 4060"),
  picks=[("Best Windows path","32GB Windows laptop with RTX","32GB of RAM first, and an NVIDIA RTX card with 8GB or more for speed.","32GB RAM gaming laptop RTX 4060"),
         ("Quiet path","Mac mini 32GB","Easier than a MacBook at a desk. Memory is built in, so buy 32GB.","Mac mini M6 32GB"),
         ("Often smarter","Beelink SER8 mini PC","Upgradeable RAM, quiet 24/7 box when a thin laptop cannot be upgraded.","Beelink SER8 8845HS mini PC")],
  cols=["Path","Memory","Best for","Notes"],
  rows=[("Windows laptop","32GB, upgradeable if you can","Portable Windows Ollama","Look for an RTX card with 8GB+","32GB RAM gaming laptop RTX 4060"),
        ("MacBook or Mac mini","24GB or 32GB unified","Quiet and simple","Memory cannot be added later","Mac mini M6 32GB"),
        ("Mini PC instead","32GB SO-DIMM","Desk use, 24/7","Often cheaper than a new laptop","Beelink SER8 8845HS mini PC")]),
 "best-cpu-for-local-ai.html": dict(
  title="Best CPU for Local AI and Ollama (2026)",
  seo="Best CPU for Local AI and Ollama (2026)",
  desc="Best CPU for local AI: upgrade RAM or a GPU first on a recent PC, and what to look for if you are buying a new processor for Ollama.",
  short="Best CPU for local AI", cat="Hardware",
  top_cta=("Keep a recent CPU. Add RAM or a 12GB GPU first.","32GB RAM kit"),
  picks=[("Do this first","32GB RAM kit","Usually beats a new CPU for what you can run.","32GB RAM kit"),
         ("If you need speed","NVIDIA RTX 3060 12GB","The upgrade that changes how Ollama feels, if it will fit.","RTX 3060 12GB graphics card"),
         ("New desktop path","AMD Ryzen 7 AM5","Mid-range chip on a DDR5 board you can upgrade later.","AMD Ryzen 7 AM5 processor")],
  cols=["Situation","Buy this","Why"],
  rows=[("Recent PC, 16GB RAM","32GB RAM kit","Fits bigger models without a CPU swap","32GB RAM kit"),
        ("Desktop with a free slot","RTX 3060 12GB","Bigger speed jump than a new processor","RTX 3060 12GB graphics card"),
        ("New desktop build","Ryzen 7 on AM5","DDR5, enough cores, CPU can be swapped later","AMD Ryzen 7 AM5 processor")]),
 "which-ram-gpu-upgrade-fits.html": dict(
  title="Which RAM or GPU Upgrade Fits My CPU and Motherboard? (2026)",
  seo="Which RAM or GPU Upgrade Fits My PC? (2026)",
  desc="Find out which RAM or graphics card will actually fit your CPU and motherboard. No download. Uses Windows Task Manager and msinfo32, with a Mac note.",
  short="Which RAM or GPU upgrade fits", cat="Setup",
  top_cta=("No download: check DDR type, slots, PCIe space and power supply in your browser.","32GB RAM kit"),
  picks=[("Most common win","32GB RAM kit","Matched DDR4 or DDR5 kit, desktop or SO-DIMM, after you confirm the type.","32GB RAM kit"),
         ("Best speed, if it fits","NVIDIA RTX 3060 12GB","Needs a desktop slot, space in the case, and about a 550W power supply.","RTX 3060 12GB graphics card"),
         ("If the power supply is weak","650W 80 Plus Gold power supply","Upgrade the power supply first when a 12GB card will not be safe.","650W 80 Plus Gold ATX power supply")],
  cols=["Upgrade","Must match","Skip if"],
  rows=[("RAM kit","DDR4 or DDR5, and DIMM vs SO-DIMM size","Memory is soldered or LPDDR","32GB RAM kit"),
        ("Graphics card","Desktop PCIe slot, case space, enough PSU watts","Laptop, most mini PCs, or any Mac","RTX 3060 12GB graphics card"),
        ("Power supply first","650W or 750W with a PCIe cable","The current unit is already strong enough","650W 80 Plus Gold ATX power supply")]),
 "amd-gpu-for-local-ai.html": dict(
  title="Can You Run Local AI on an AMD GPU? Radeon RX 7000 and 9000 Guide (2026)",
  seo="Can You Run Local AI on an AMD GPU? (2026)",
  desc="Can you run local AI on an AMD GPU? Yes for chat in Ollama and LM Studio. What Ollama lists for Radeon RX 7000 and 9000 cards on Windows, VRAM by model size, and five AMD picks vs Nvidia.",
  short="Can you run local AI on an AMD GPU?", crumb="AMD GPU for local AI", cat="Hardware",
  top_cta=("Budget AMD pick: the Radeon RX 9060 XT 16GB, the AMD rival to the RTX 5060 Ti 16GB.","dp:B0F9LN5VZ6"),
  picks=[("Budget AMD","AMD Radeon RX 9060 XT 16GB","16GB, the same memory as the RTX 5060 Ti 16GB. Fits 14B and 20B models.","dp:B0F9LN5VZ6"),
         ("Faster 16GB","AMD Radeon RX 9070 XT 16GB","16GB on a wider 256-bit bus. AMD's rival to the RTX 5070 Ti.","dp:B0DW4FRCQR"),
         ("Most memory","AMD Radeon RX 7900 XTX 24GB","24GB for 30B to 32B models. More memory than the 16GB RTX 5080.","dp:B0BNLSW23M")],
  cols=["AMD card","VRAM","Compares to","Runs well"],
  rows=[("Radeon RX 9060 XT 16GB","16GB","RTX 5060 Ti 16GB","14B to 20B","dp:B0F9LN5VZ6"),
        ("Radeon RX 9070 16GB","16GB","RTX 5070 (12GB)","14B to 20B","dp:B0DTHN37BP"),
        ("Radeon RX 9070 XT 16GB","16GB","RTX 5070 Ti (16GB)","14B to 20B","dp:B0DW4FRCQR"),
        ("Radeon RX 7900 XT 20GB","20GB","RTX 5070 Ti or 5080 (16GB)","20B, some 30B","dp:B0BNLSDRKB"),
        ("Radeon RX 7900 XTX 24GB","24GB","RTX 5080 (16GB)","30B to 32B","dp:B0BNLSW23M")]),

}
ORDER = ["local-ai-vs-cloud-ai-cost.html","which-ram-gpu-upgrade-fits.html","how-much-ram-vram-for-ollama.html","how-much-vram-for-llama-3-70b.html","best-budget-gpu-for-ollama.html","rtx-5060-ti-16gb-vs-rtx-3060-12gb-for-ai.html","6gb-gpu-ai-video-real-logs.html","best-mini-pc-for-local-ai.html","best-laptop-for-local-ai.html","best-cpu-for-local-ai.html","gmktec-evo-x2-local-llm.html","mac-mini-m6-ollama-which-config.html",
         "budget-ai-pc-under-1000.html","old-pc-8gb-ram-lfm3-ollama.html","best-ollama-models-16gb-ram.html","ollama-windows-requirements.html","install-ollama-open-webui-windows.html","small-business-ai-server.html","amd-gpu-for-local-ai.html"]

def svg(name):
    d = {"wrench":'<path d="M14.7 6.3a4 4 0 0 0-5.4 5.4L3 18l3 3 6.3-6.3a4 4 0 0 0 5.4-5.4l-2.5 2.5-2.4-.6-.6-2.4z"/>',
         "chip":'<rect x="6" y="6" width="12" height="12" rx="2"/><path d="M9 2v4M15 2v4M9 18v4M15 18v4M2 9h4M2 15h4M18 9h4M18 15h4"/>',
         "gpu":'<rect x="2" y="6" width="20" height="11" rx="2"/><circle cx="8" cy="11.5" r="2.5"/><circle cx="16" cy="11.5" r="2.5"/><path d="M5 17v3"/>',
         "box":'<rect x="4" y="7" width="16" height="10" rx="2"/><path d="M8 14h3"/>',
         "ram":'<rect x="2" y="7" width="20" height="9" rx="1"/><path d="M6 16v3M10 16v3M14 16v3M18 16v3M6 10h2M11 10h2M16 10h2"/>',
         "spark":'<path d="M12 3l2 6 6 2-6 2-2 6-2-6-6-2 6-2z"/>',
         "tool":'<path d="M4 20h16M6 16l6-12 6 12"/><path d="M9 11h6"/>',
         "down":'<path d="M12 3v12M7 10l5 5 5-5M4 20h16"/>',
         "cloud":'<path d="M7 18h10a4 4 0 0 0 .5-8A6 6 0 0 0 6 9.5 4.3 4.3 0 0 0 7 18z"/>',
         "money":'<rect x="2" y="6" width="20" height="12" rx="2"/><circle cx="12" cy="12" r="3"/>'}[name]
    return f'<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">{d}</svg>'
ICON = {"rtx-5060-ti-16gb-vs-rtx-3060-12gb-for-ai.html":"gpu","local-ai-vs-cloud-ai-cost.html":"cloud","how-much-ram-vram-for-ollama.html":"ram","best-budget-gpu-for-ollama.html":"gpu","6gb-gpu-ai-video-real-logs.html":"gpu","best-mini-pc-for-local-ai.html":"box",
        "budget-ai-pc-under-1000.html":"money","best-ollama-models-16gb-ram.html":"spark","install-ollama-open-webui-windows.html":"down","small-business-ai-server.html":"chip","mac-mini-m6-ollama-which-config.html":"box","how-much-vram-for-llama-3-70b.html":"gpu","gmktec-evo-x2-local-llm.html":"box","old-pc-8gb-ram-lfm3-ollama.html":"spark","ollama-windows-requirements.html":"down","best-laptop-for-local-ai.html":"box","best-cpu-for-local-ai.html":"chip","which-ram-gpu-upgrade-fits.html":"tool","amd-gpu-for-local-ai.html":"gpu"}

TRUST = """<div class="trust"><div class="ic">""" + svg("wrench") + """</div><div><p><strong>Who picks these:</strong> Blake, the guy behind AI Pick Vault. 47 years of hands-on fixing things and troubleshooting PCs. These picks come from what actually fits in memory and what is least likely to cause headaches on a normal Windows PC, not from lab benchmarks.</p><p class="meta">No brand pays for placement. Amazon links are affiliate links.</p></div></div>"""
DISC = '<p class="disc">Affiliate note: as an Amazon Associate I earn from qualifying purchases, at no extra cost to you. Prices change constantly, so we do not list them. Click through for the current price.</p>'

SUFFIX = " | AI Pick Vault"
DEFAULT_OG = "https://aipickvault.com/images/og-image.png"

def seo_title(t):
    """Keep <title> at or under ~65 chars: drop the brand suffix if it would overflow."""
    base = t[:-len(SUFFIX)] if t.endswith(SUFFIX) else t
    return base + SUFFIX if len(base + SUFFIX) <= 65 else base

def head(title, desc, canon, ld, og_img=None, keep_suffix=False):
    title = title if keep_suffix else seo_title(title)
    og_img = og_img or DEFAULT_OG
    img = (f'\n<meta property="og:image" content="{og_img}">'
           f'\n<meta name="twitter:title" content="{html.escape(title)}">'
           f'\n<meta name="twitter:description" content="{html.escape(desc)}">'
           f'\n<meta name="twitter:image" content="{og_img}">')
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{html.escape(title)}</title>
<meta name="description" content="{html.escape(desc)}">
<link rel="canonical" href="{canon}">
<meta name="robots" content="index,follow,max-image-preview:large">
<meta name="theme-color" content="#0f172a">
<meta property="og:type" content="article">
<meta property="og:title" content="{html.escape(title)}">
<meta property="og:description" content="{html.escape(desc)}">
<meta property="og:url" content="{canon}">
<meta property="og:site_name" content="AI Pick Vault">{img}
<meta name="twitter:card" content="summary_large_image">
<link rel="stylesheet" href="/assets/site.css">
{ld}
</head>
<body>
<header class="nav"><div class="wrap"><a class="logo" href="/">AI <span>Pick</span> Vault</a><nav><a href="/" class="hide-m">Home</a><a href="/ai-news/">AI News</a><a href="/local-ai/" class="on">Local AI</a><a href="/ai-for-beginners/">New to AI</a><a href="/check-my-pc/">Check PC</a>{KOFI_NAV}</nav></div></header>
"""

def foot(sticky_label, sticky_q):
    return KOFI_BLOCK + f"""<footer><div class="wrap"><p><strong>Affiliate disclosure:</strong> As an Amazon Associate I earn from qualifying purchases. AI Pick Vault may also earn commissions from other retailers via affiliate links, at no extra cost to you.</p>
<p>AI Pick Vault: run AI on your own Windows PC on a budget. Picks by Blake.</p>
{KOFI_FOOTER_INNER}<p><a href="https://www.facebook.com/profile.php?id=61591786414639" target="_blank" rel="noopener">Facebook</a><a href="https://www.youtube.com/@AIPickVault" target="_blank" rel="noopener">YouTube</a><a href="https://www.tiktok.com/@aipickvault" target="_blank" rel="noopener">TikTok</a></p>
<p><a href="/">Home</a><a href="/local-ai/">Local AI hub</a><a href="/picks/">All picks</a><a href="/about/">About</a><a href="/contact.html">Contact</a><a href="/llms.txt">llms.txt</a></p></div></footer>
<div class="sticky"><span>{html.escape(sticky_label)}</span>{KOFI_BTN_SM}{btn(sticky_q,"Check price on Amazon","btn sm")}</div>
</body>
</html>
"""

RAMBTNS = [("Desktop DDR4 (DIMM)","32GB DDR4 3200 desktop RAM kit 2x16GB"),("Desktop DDR5 (DIMM)","32GB DDR5 6000 desktop RAM kit 2x16GB"),
           ("Laptop / mini PC DDR4 (SO-DIMM)","32GB DDR4 3200 SODIMM kit 2x16GB"),("Laptop / mini PC DDR5 (SO-DIMM)","32GB DDR5 5600 SODIMM kit 2x16GB")]
def ram_btns():
    return '<div class="ram-btns">' + "".join(f'<div><b>{html.escape(l)}</b>{btn(q,"Check matched 2x16GB kit","btn sm")}</div>' for l,q in RAMBTNS) + '</div>'
RAMFIT_FULL = """<section class="ramfit" id="ram-compat"><p class="kicker">Before you buy RAM</p><h2>Will this RAM work in my PC?</h2>
<p>RAM is the cheapest local AI upgrade, but only if you buy the right type. Five checks:</p>
<ol>
<li><strong>DDR4 vs DDR5 are not interchangeable.</strong> The notch is in a different place, so a DDR5 stick will not fit a DDR4 slot. Your CPU platform and motherboard decide which one you need. AMD AM4 (Ryzen 1000 to 5000) is DDR4. AMD AM5 (Ryzen 7000 and newer) is DDR5 only. Intel 12th to 14th gen boards are either DDR4 or DDR5 depending on the board model, never both, so check yours.</li>
<li><strong>Desktop vs laptop size.</strong> Desktops use full size DIMMs. Laptops and most mini PCs use the short SO-DIMM. Same DDR type, different size, not swappable.</li>
<li><strong>Soldered memory cannot be upgraded.</strong> Many thin laptops and some mini PCs (and every Mac mini) use LPDDR5 soldered to the board. If the spec sheet says LPDDR or "onboard", there are no slots, so buy enough memory up front: 32GB minimum for local AI, 64GB or more for 30B+ models.</li>
<li><strong>Speed runs at the slowest link.</strong> RAM runs at the lowest speed supported by the CPU, the motherboard and the kit. A faster kit just downclocks, which is safe. Out of the box most kits run at a slower JEDEC default speed (for example DDR4 2133 or DDR5 4800). To get the rated speed, turn on XMP (Intel) or EXPO (AMD) in the BIOS.</li>
<li><strong>Capacity limits.</strong> Every board has a max per slot and a max total (common examples: 32GB per slot and 64GB total on older DDR4 boards, 48GB per slot and 192GB total on newer DDR5 boards; many mini PCs top out at 64GB or 96GB). The board maker's spec page lists it.</li>
</ol>
<h3>How to check what you have (2 minutes)</h3>
<ul>
<li><strong>Task Manager &gt; Performance &gt; Memory</strong> shows your total RAM, speed, slots used (for example "2 of 4") and form factor (DIMM or SO-DIMM).</li>
<li><strong>CPU-Z</strong> (free) &gt; Memory and SPD tabs show DDR4 or DDR5 and the exact sticks installed.</li>
<li><strong>msinfo32</strong> (press Windows key, type msinfo32) shows your motherboard maker and model ("BaseBoard Product"). Search that model plus "specifications" or "QVL" on the maker's site to see the supported RAM type, speed and max capacity.</li>
</ul>
<p><strong>Buy a matched kit.</strong> Mixing different kits, even the same size and speed, can cause crashes, failed boots or forced slow speeds. Replace with one matched 2 stick kit instead of adding a single stick to what you have.</p>
""" 
RAMFIT_SHORT = """<section class="ramfit" id="ram-compat"><p class="kicker">Before you buy RAM</p><h2>Will this RAM work in my PC?</h2>
<ul>
<li><strong>Match the type:</strong> DDR4 and DDR5 do not fit each other's slots. AM4 is DDR4, AM5 is DDR5, Intel 12th to 14th gen boards are one or the other.</li>
<li><strong>Match the size:</strong> desktops take DIMMs, laptops and mini PCs take SO-DIMMs. Soldered LPDDR5 cannot be upgraded at all.</li>
<li><strong>Check in 2 minutes:</strong> Task Manager &gt; Performance &gt; Memory shows speed, slots used and form factor. msinfo32 shows your board model, so you can check its spec or QVL page.</li>
<li><strong>Buy one matched kit</strong> and enable XMP or EXPO in the BIOS to get the rated speed. <a href="/local-ai/how-much-ram-vram-for-ollama.html#ram-compat">Full RAM compatibility checklist</a>.</li>
</ul>
"""
RAMFIT = {"how-much-ram-vram-for-ollama.html":"full","best-mini-pc-for-local-ai.html":"full","budget-ai-pc-under-1000.html":"full","best-ollama-models-16gb-ram.html":"short","best-laptop-for-local-ai.html":"short","best-cpu-for-local-ai.html":"short","ollama-windows-requirements.html":"short"}
def ramfit(fn):
    k = RAMFIT.get(fn)
    if not k: return ""
    return (RAMFIT_FULL if k=="full" else RAMFIT_SHORT) + ram_btns() + "</section>"

def quick(g):
    rows = "".join(f'<div class="row"><div><span class="badge">{html.escape(b)}</span><b>{html.escape(n)}</b><small>{html.escape(w)}</small></div>{btn(q)}</div>' for b,n,w,q in g["picks"])
    return f'<section class="quick" aria-label="Quick picks"><p class="lab">Quick pick: short on time?</p><div class="qp">{rows}</div></section>'

def table(g):
    cols = g.get("cols")
    if not cols: return ""
    th = "".join(f"<th>{c}</th>" for c in cols) + ("<th>Price</th>" if cols[-1] != "Get it" else "")
    if cols[-1] == "Get it": th = "".join(f"<th>{c}</th>" for c in cols)
    trs = ""
    for r in g["rows"]:
        cells = list(r[:-1]); q = r[-1]
        if cols[-1] == "Get it": cells = cells[:-1]
        tds = f"<td><b>{html.escape(cells[0])}</b></td>" + "".join(f"<td>{html.escape(c)}</td>" for c in cells[1:])
        trs += f"<tr>{tds}<td>{btn(q,'Check price','btn sm')}</td></tr>"
    return f'<div class="sec-h" id="compare" style="margin-top:36px"><p class="kicker">Side by side</p><h2>Comparison at a glance</h2></div><div class="tbl"><table><thead><tr>{th}</tr></thead><tbody>{trs}</tbody></table></div>'

def video(g):
    v = g.get("video")
    if not v: return ""
    return f'<figure class="vid"><video controls preload="none" playsinline poster="/videos/{v}.jpg" width="360" height="640"><source src="/videos/{v}.mp4" type="video/mp4"></video><figcaption><p class="kicker">Watch</p><p><strong>{html.escape(g["vcap"])}</strong></p><p class="meta">Prefer reading? The full guide is below.</p></figcaption></figure>'

def clean_article(a):
    a = re.sub(r'<p><strong>(Quick pick|Short answer):</strong>', r'<p><strong>\1:</strong>', a)
    a = a.replace(" \u2014 ", ", ").replace("\u2014", ", ")
    a = re.sub(r'class="[^"]*\b(text-sm text-slate-[45]00[^"]*)"', 'class="text-sm"', a)
    def fix(m):
        t = m.group(0)
        t = re.sub(r'\s(target|rel)="[^"]*"', "", t)
        return t[:-1] + f" {REL}>"
    a = re.sub(r'<a\s[^>]*href="https://www\.amazon\.com[^"]*"[^>]*>', fix, a)
    return a

def ld_blocks(s):
    out=[]
    for b in re.findall(r'<script type="application/ld\+json">(.*?)</script>', s, re.S):
        out.append(b.strip())
    return out

CHECK_CTA = ('<a class="card feature" href="/check-my-pc/"><div class="ico">' + svg("chip") + '</div><div><p class="kicker">Free tool</p>'
             '<h3>Will AI run on my PC? Check in 1 minute.</h3><p>Our free tool looks at your computer and tells you, in plain words, what AI it can run today and the one thing to add if it needs help. Nothing to download. Nothing leaves your PC.</p>'
             '<span class="go">Check my PC &rarr;</span></div></a>')
CHECK_ON = tuple(ORDER)


# Direct answers for the two pages that now rank #4, plus shared related-guide lists.
ANSWER = {
 "best-budget-gpu-for-ollama.html": (
  "The best budget GPU for Ollama on a Windows PC is the RTX 3060 12GB. It is the cheapest card that runs 8B to 14B models fully on the card. If you want 14B to 20B models, step up to a 16GB card such as the RTX 5060 Ti 16GB.",
  "Last tested Dec 7 2026. These picks follow the VRAM and model-size notes on this page, not new lab benchmarks."),
 "best-ollama-models-16gb-ram.html": (
  "On a 16GB Windows PC, start with a 7B or 8B Q4 model such as Qwen2.5 or Qwen3 7B to 8B, or Llama 3.1 or 3.2 8B. That size class is the daily driver on this page for chat, rewrites, and light coding. Stretch to a 14B Q4 model only if you have headroom and close extra apps; skip 70B on 16GB of RAM.",
  "Last tested Dec 7 2026. The size classes and 16GB RAM notes on this page still apply."),
 "amd-gpu-for-local-ai.html": (
  "Yes. Ollama and LM Studio can run chat models on AMD Radeon RX 7000 and RX 9000 cards on Windows. Ollama's hardware page lists the RX 7900 XTX and RX 7900 XT for ROCm on Windows and says its Vulkan support adds more AMD cards. Image and video tools like ComfyUI and Stable Diffusion still run best on Nvidia.",
  "Software support checked against the Ollama, LM Studio and ComfyUI docs on Dec 7, 2026. No benchmarks or prices are listed."),
}
NEW_PAGES = [
 ("ollama-windows-requirements.html", "Ollama Windows requirements"),
 ("best-laptop-for-local-ai.html", "Best laptop for local AI"),
 ("best-cpu-for-local-ai.html", "Best CPU for local AI"),
 ("which-ram-gpu-upgrade-fits.html", "Which RAM or GPU upgrade fits"),
 ("6gb-gpu-ai-video-real-logs.html", "6GB GPU for AI pictures and video"),
 ("old-pc-8gb-ram-lfm3-ollama.html", "Old 8GB PC: LFM3 in Ollama"),
 ("amd-gpu-for-local-ai.html", "Can you run local AI on an AMD GPU?"),
]
MEMORY_PAGES = [
 ("best-budget-gpu-for-ollama.html", "Best budget GPU for Ollama"),
 ("how-much-ram-vram-for-ollama.html", "How much RAM and VRAM for Ollama"),
 ("how-much-vram-for-llama-3-70b.html", "How much VRAM for Llama 3.3 70B"),
 ("amd-gpu-for-local-ai.html", "Can you run local AI on an AMD GPU?"),
]
MEMORY_ON = {fn for fn, _ in MEMORY_PAGES} | {"best-ollama-models-16gb-ram.html"}

def _aside(kicker, items, skip=None):
    lis = "".join(f'<li><a href="/local-ai/{fn}">{html.escape(title)}</a></li>' for fn, title in items if fn != skip)
    return f'<aside class="more"><p class="kicker">{kicker}</p><ul>{lis}</ul></aside>' if lis else ""

def answer_html(fn):
    a = ANSWER.get(fn)
    if not a:
        return ""
    para, note = a
    return f'<p>{html.escape(para)}</p>\n' + TOP_TABLE.get(fn, "") + f'<p class="meta">{html.escape(note)}</p>\n'

# Compact summary tables placed right under the direct answer (Dec 14 2026 SEO fix), so the
# comparison answers the search on the first screen. Facts copied from each page's own tables/tiers.
TOP_TABLE = {
 "best-budget-gpu-for-ollama.html": '<style>#top-compare table{min-width:0;text-align:left}#top-compare th,#top-compare td{white-space:normal}@media(max-width:600px){#top-compare th,#top-compare td{padding:8px 6px;font-size:.84rem}#top-compare caption{font-size:.9rem}}</style><div class="tbl" id="top-compare"><table><caption style="text-align:left;font-weight:700;padding:6px 8px">Best budget GPU for Ollama: quick comparison</caption><thead><tr><th>Card</th><th>VRAM</th><th>Runs well</th><th>Power</th></tr></thead><tbody><tr><td><b>RTX 3060 12GB</b> (best value)</td><td>12GB</td><td>8B to 14B</td><td>170W</td></tr><tr><td><b>RTX 5060 Ti 16GB</b> (best new card)</td><td>16GB</td><td>14B to 20B</td><td>180W</td></tr><tr><td><b>RTX 4060 Ti 16GB</b></td><td>16GB</td><td>14B to 20B (slower)</td><td>165W</td></tr><tr><td><b>RTX 3090 24GB (used)</b> (big models)</td><td>24GB</td><td>30B to 32B</td><td>350W</td></tr></tbody></table></div>\n',
 "best-ollama-models-16gb-ram.html": '<style>#top-compare table{min-width:0;text-align:left}#top-compare th,#top-compare td{white-space:normal}@media(max-width:600px){#top-compare th,#top-compare td{padding:8px 6px;font-size:.84rem}#top-compare caption{font-size:.9rem}}</style><div class="tbl" id="top-compare"><table><caption style="text-align:left;font-weight:700;padding:6px 8px">Best Ollama models for 16GB RAM: quick comparison</caption><thead><tr><th>Tier</th><th>Models (Q4)</th><th>On 16GB RAM</th></tr></thead><tbody><tr><td><b>A: Daily driver (start here)</b></td><td>Qwen2.5 / Qwen3 ~7B-8B, or Llama 3.1/3.2 ~8B</td><td>Best balance of speed and usefulness</td></tr><tr><td><b>B: Smarter / coding lean</b></td><td>Mistral / Mixtral-small ~7B-12B, or DeepSeek-Coder / Qwen-Coder ~7B</td><td>Workable if you close Chrome tabs and avoid huge contexts</td></tr><tr><td><b>C: Stretch</b></td><td>~14B Q4 (some Qwen / Llama / Mistral variants)</td><td>Only with headroom; often slow and swap-prone</td></tr><tr><td><b>Skip</b></td><td>70B / 72B full models</td><td>Not on 16GB</td></tr></tbody></table></div>\n',
}
UPDATED_OVERRIDE = {fn: "Dec 14, 2026" for fn in TOP_TABLE}

def memory_links(fn):
    return _aside("GPU, VRAM and RAM guides", MEMORY_PAGES, skip=fn) if fn in MEMORY_ON else ""

def new_pages_aside(skip=None):
    return _aside("New guides", NEW_PAGES, skip=skip)

def new_pages_cards():
    """Compact card row of the six newer guides, for the Local AI hub."""
    cards = []
    for fn, title in NEW_PAGES:
        g = GUIDES[fn]
        desc = g["desc"][:115].rsplit(" ", 1)[0] + "..."
        cards.append(
            f'<a class="card" href="/local-ai/{fn}"><div class="ico">{svg(ICON[fn])}</div>'
            f'<p class="kicker" style="margin-top:8px">{g["cat"]}</p><h3>{html.escape(title)}</h3>'
            f'<p>{html.escape(desc)}</p><span class="go">Read guide &rarr;</span></a>'
        )
    return '<div class="grid">' + "".join(cards) + "</div>"

def top_cta(g):
    """First-screen 'See the price on Amazon' button (Nov 9 scorecard CTA)."""
    t = g.get("top_cta")
    if not t: return ""
    label, q = t
    return f'<div class="cta-row" style="align-items:center"><span class="meta">{html.escape(label)}</span>{btn(q, "See the price on Amazon")}</div>\n'

def build_guide(fn, g):
    p = ROOT/"local-ai"/fn
    s = p.read_text(encoding="utf-8")
    art = re.search(r'<article[^>]*>(.*?)</article>', s, re.S).group(1).strip()
    upd = re.search(r'Updated ([A-Z][a-z]{2} \d{1,2}, \d{4})', s)
    canon = f"https://aipickvault.com/local-ai/{fn}"
    lds = [b for b in ld_blocks(s) if '"ItemList"' not in b and '"VideoObject"' not in b]
    if not any("BreadcrumbList" in b for b in lds):
        crumb_name = g.get("crumb") or g["short"]
        lds.append(json.dumps({"@context":"https://schema.org","@type":"BreadcrumbList","itemListElement":[
            {"@type":"ListItem","position":1,"name":"Home","item":"https://aipickvault.com/"},
            {"@type":"ListItem","position":2,"name":"Local AI","item":"https://aipickvault.com/local-ai/"},
            {"@type":"ListItem","position":3,"name":crumb_name,"item":canon},
        ]}))
    items = [{"@type":"ListItem","position":i+1,"name":n,"url":canon+"#compare"} for i,(_,n,_,_) in enumerate(g["picks"])]
    lds.append(json.dumps({"@context":"https://schema.org","@type":"ItemList","name":g["short"]+": quick picks","itemListElement":items}))
    # refresh headline/description inside Article schema
    lds = [re.sub(r'"headline": "[^"]*"', '"headline": '+json.dumps(g["title"]), b) for b in lds]
    if fn in TOP_TABLE:
        lds = [re.sub(r'"dateModified": "\d{4}-\d{2}-\d{2}"', lambda m: m.group(0) if m.group(0)[-11:-1] >= "2026-12-14" else '"dateModified": "2026-12-14"', b) for b in lds]
    if "yt" in g: lds.append(json.dumps(video_ld()))
    ld = "\n".join(f'<script type="application/ld+json">{b}</script>' for b in lds)
    h1 = html.unescape(re.search(r'<h1[^>]*>(.*?)</h1>', s, re.S).group(1)).strip()
    v = g.get("video")
    out = head(g.get("seo", g["title"])+" | AI Pick Vault", g["desc"], canon, ld, f"https://aipickvault.com/videos/{v}.jpg" if v else None, keep_suffix=g.get("keep_suffix", False))
    others = "".join(f'<li><a href="/local-ai/{o}">{html.escape(GUIDES[o]["short"])}</a></li>' for o in ORDER if o != fn)
    upd_date = UPDATED_OVERRIDE.get(fn) or ("Dec 7, 2026" if fn in ANSWER else (upd.group(1) if upd else "Oct 23, 2026"))
    extras = [x for x in (memory_links(fn), new_pages_aside(skip=fn) if fn in ANSWER else "") if x]
    mid = "".join(x + "\n" for x in extras)
    out += f"""<section class="hero sm"><div class="wrap narrow">
<p class="kicker"><a href="/local-ai/">Local AI</a> &middot; {g['cat']}</p>
<h1>{html.escape(h1)}</h1>
{answer_html(fn)}<p class="meta">Updated {upd_date} &middot; By Blake, AI Pick Vault &middot; <a href="#compare">Jump to comparison</a></p>
{top_cta(g)}</div></section>
<main class="wrap narrow">
{DISC}
{CHECK_CTA if fn in CHECK_ON else ''}
{mid}{quick(g)}
{table(g)}
{ramfit(fn)}
{video(g)}
{yt_embed(g["yt"] or None) if "yt" in g else ""}
<article>
{clean_article(art)}
</article>
<section class="quick" aria-label="Ready to buy"><p class="lab">Ready to buy?</p><div class="qp">{"".join(f'<div class="row"><div><b>{html.escape(n)}</b><small>{html.escape(w)}</small></div>{btn(q)}</div>' for _,n,w,q in g["picks"])}</div></section>
{TRUST}
<aside class="more"><p class="kicker">Keep reading</p><ul><li><a href="/local-ai/">&larr; Local AI hub and Start here path</a></li>{others}</ul></aside>
</main>
"""
    out += foot(g["picks"][0][1], g["picks"][0][3])
    if fn in NEWEGG_PAGES: out = add_newegg(out)
    p.write_text(out, encoding="utf-8")

if __name__ == "__main__":
    for fn, g in GUIDES.items(): build_guide(fn, g)
    print("built", len(GUIDES))
