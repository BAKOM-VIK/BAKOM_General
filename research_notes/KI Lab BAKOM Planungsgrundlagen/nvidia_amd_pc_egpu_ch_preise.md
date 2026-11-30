# NVIDIA / AMD / PC hardware and eGPU for local LLMs, with Swiss prices (as of 30 November 2026)

Reading notes for the report writer
- All pages were fetched on 30 Nov 2026. Shop listing pages carry no printed date; where a page prints a date it is given.
- Swiss shop access: only alternate.ch, brentford.com, jouleperformance.com (ch_de), frame.work/ch, dalco.ch and littlebit.ch could be read. digitec.ch, galaxus.ch, brack.ch, toppreise.ch, geizhals, interdiscount.ch, mediamarkt.ch, lenovo.com/ch, hp.com/ch and marketplace.nvidia.com/de-ch refused automated access (HTTP 403/503). No number from those sites is reported. pcp.ch and techmania.ch redirect to a "steg-liquidation" page.
- "Not purchasable" = alternate.ch shows a price but the notice "Artikel kann derzeit nicht gekauft werden".
- Prices at brentford.com are labelled "Inkl. MwSt."; the alternate.ch product page that was opened states the price includes VAT; Joule Performance states "inkl. MwSt"; Framework states "VAT included".
- UNVERIFIED = seen only in a search snippet or secondary write-up, not confirmed on a primary page.

## 1. Current GPU line-up and Swiss street prices; is a newer generation announced?

### Takeaway
Graphics cards with a lot of memory have become drastically more expensive in the 2026 memory shortage: an RTX 5090 (32 GB) costs from CHF 7,717 at Swiss retail and CHF 6,670 as an added card in an integrator system (launch list price EUR 2,099), an RTX PRO 6000 Blackwell (96 GB) CHF 14,500 to 15,400. No RTX 50 Super card has shipped and no RTX 60 has been announced; per GB of memory the RTX 5090 is now the most expensive NVIDIA option, not the cheapest.

### Cited Findings
NVIDIA GeForce
- RTX 5090 32 GB at alternate.ch: 62 search results; cheapest in-stock cards Gigabyte Windforce OC 32G CHF 7,717 and MSI Suprim SOC CHF 7,729; other in-stock cards CHF 7,943 to 10,642; several ASUS cards listed at CHF 12,137 to 12,313 are not purchasable — [alternate.ch, sorted by price](https://www.alternate.ch/listing.xhtml?q=rtx+5090&s=price_asc); [alternate.ch listing](https://www.alternate.ch/listing.xhtml?q=rtx+5090)
- RTX 5090 at the Swiss integrator Brentford, as an additional card in a configured system: +CHF 6,670 ("ab Lager"); as an upgrade from an RTX 5070 Ti: +CHF 5,100 — [brentford A282](https://www.brentford.com/brentford-a282-amd-trx50-ai-system.html)
- RTX 5090 specification: 32 GB GDDR7, 575 W total graphics power, 1000 W recommended system power, 304 mm long; the NVIDIA page and its navigation list no RTX 5090 Ti/Super and no RTX 50 SUPER series — [nvidia.com RTX 5090](https://www.nvidia.com/en-us/geforce/graphics-cards/50-series/rtx-5090/)
- RTX 5080 16 GB: from CHF 1,625 in stock (Gainward Python III); no RTX 5080 SUPER or 5070 Ti SUPER appears in the results — [alternate.ch](https://www.alternate.ch/listing.xhtml?q=rtx+5080)
- Germany, for context: no RTX 5090 below EUR 5,999 in the PCGH price comparison since 2 Oct 2026; launch list price EUR 2,099; PCGH estimates manufacturing cost at EUR 775 to 970 and attributes roughly EUR 2,900 net to a scarcity mark-up; reports that AI server operators buy RTX 5090 in bulk; "no quick easing is expected" (article dated 6 Oct 2026) — [PCGH report](https://www.pcgameshardware.de/Geforce-RTX-5090-Grafikkarte-281029/Specials/Preis-6000-Euro-Kosten-BOM-Marge-Nvidia-Handel-1555831/)
- 10 Sep 2026: at least EUR 5,249 in Germany, above USD 5,000 in the USA; RTX 5080 from EUR 1,449 — [PCGH news](https://www.pcgameshardware.de/Geforce-RTX-5090-Grafikkarte-281029/News/Preis-klettert-ueber-5000-Euro-1553400/)

NVIDIA RTX PRO (Blackwell)
- Official line-up and power: RTX PRO 6000 Workstation Edition 96 GB, 600 W, dual slot; RTX PRO 6000 Max-Q 96 GB, 300 W; RTX PRO 5500 Workstation Edition 84 GB, up to 600 W; RTX PRO 5000 48 GB or 72 GB, 300 W; RTX PRO 4500 32 GB, 200 W; RTX PRO 4000 24 GB, 145 W, single slot — [nvidia.com professional desktop GPUs](https://www.nvidia.com/en-us/products/workstations/professional-desktop-gpus/)
- RTX PRO 6000 Blackwell 96 GB at alternate.ch (12 results, 9 in stock): PNY Max-Q SB CHF 14,677; PNY Max-Q PB CHF 15,032; PNY/NVIDIA Workstation Edition CHF 15,393; NVIDIA Max-Q retail CHF 15,723; Server Edition CHF 21,046 — [alternate.ch](https://www.alternate.ch/listing.xhtml?q=rtx+pro+6000+blackwell)
- RTX PRO 6000 at Brentford as an additional card: Max-Q +CHF 14,460, Workstation Edition +CHF 14,960 (both "ab Lager") — [brentford A282](https://www.brentford.com/brentford-a282-amd-trx50-ai-system.html)
- RTX PRO 5000 Blackwell 72 GB: CHF 12,480 in stock; 48 GB: CHF 7,516 (PNY PB) and CHF 7,954 (PNY SB), both not purchasable; RTX PRO 4500 Blackwell 32 GB: CHF 4,475 in stock — [alternate.ch](https://www.alternate.ch/listing.xhtml?q=rtx+pro+5000+blackwell)
- Brentford additional-card prices: RTX PRO 5000 48 GB +CHF 8,080; 72 GB +CHF 8,900 ("auf Anfrage"); RTX PRO 4500 32 GB +CHF 4,780; RTX PRO 4000 24 GB +CHF 3,290 — [brentford A282](https://www.brentford.com/brentford-a282-amd-trx50-ai-system.html). The 72 GB card thus differs by CHF 3,580 between the two Swiss sources (12,480 in stock versus 8,900 on request).
- RTX PRO 5500 Blackwell (84 GB) is listed as a product at the Swiss integrator Dalco, without price — [dalco.ch](https://www.dalco.ch/); a search at alternate.ch returns no such card — [alternate.ch](https://www.alternate.ch/listing.xhtml?q=rtx+pro+5500)

AMD and Intel
- Radeon AI PRO R9700 32 GB in stock: PowerColor CHF 1,978, ASUS Turbo CHF 2,035, Sapphire CHF 2,154, Gigabyte AI TOP CHF 2,353 — [alternate.ch](https://www.alternate.ch/listing.xhtml?q=radeon+ai+pro); at Brentford +CHF 2,550 as an additional card — [brentford A282](https://www.brentford.com/brentford-a282-amd-trx50-ai-system.html)
- Intel Arc Pro in stock: B60 24 GB CHF 896 (ASRock Creator); B65 32 GB CHF 1,403 (ASRock Creator); B70 32 GB CHF 1,651 (ASUS) and CHF 1,973 (ASRock Creator) — [alternate.ch](https://www.alternate.ch/listing.xhtml?q=arc+pro)
- Arc Pro B70: 32 GB GDDR6, 230 W, dual-slot blower, about USD 949 at US launch (article dated 26 Mar 2026); software stack described as "not yet plug-and-play" — [hardware-corner](https://www.hardware-corner.net/intel-arc-b70-llm-gpu-march-31/)
- vLLM supports AMD GPUs with ROCm 6.3 or above (Radeon RX 7900 and 9000 series, Ryzen AI MAX from ROCm 7.0.2) and "initially supports basic model inference and serving" on Intel Arc GPUs — [vLLM docs](https://docs.vllm.ai/en/latest/getting_started/installation/gpu.html)

Newer generation / purchase timing
- RTX 50 Super: not launched. Notebookcheck (published 8 Jun 2026, page updated 5 Oct 2026) reports a Benchlife rumour of an unveiling at CES 2027 with 24 GB for the 5080 Super and 5070 Ti Super, and itself calls scepticism "completely warranted" — [Notebookcheck](https://www.notebookcheck.net/Nvidia-RTX-50-Super-series-launch-tipped-once-again-later-than-expected.1317926.0.html)
- RTX 60 (Rubin): no NVIDIA announcement. Rumour of 15 Sep 2026 (Moore's Law is Dead): launch targeted for the first half of 2027, "plans could still change"; earlier rumours said second half of 2027; a related headline of 16 Sep 2026 says it will skip 2027 — [Notebookcheck](https://www.notebookcheck.net/Nvidia-RTX-60-series-reportedly-greenlit-for-early-2027-launch.1399287.0.html)
- PCGH (6 Oct 2026): NVIDIA has announced no RTX 5090 successor; the RTX 50 Super series "has reportedly been on hold for months because of memory prices" — [PCGH report](https://www.pcgameshardware.de/Geforce-RTX-5090-Grafikkarte-281029/Specials/Preis-6000-Euro-Kosten-BOM-Marge-Nvidia-Handel-1555831/)

### Inferences
- Price per GB of GPU memory from the Swiss prices above (own arithmetic): RTX 5090 CHF 208 to 241/GB; RTX PRO 6000 CHF 151 to 160/GB; RTX PRO 4500 CHF 140 to 149/GB; RTX PRO 5000 72 GB CHF 124 to 173/GB; Radeon AI PRO R9700 CHF 62 to 80/GB; Arc Pro B70 CHF 52 to 62/GB. The old rule "several RTX 5090 are cheaper than one RTX PRO 6000" no longer holds: three RTX 5090 (96 GB, 1,725 W) cost CHF 20,000 to 23,000, one RTX PRO 6000 (96 GB, 300 or 600 W) CHF 14,500 to 15,400.
- An RTX PRO 5000 Blackwell 48 GB (CHF 7,516 to 8,080, 300 W) costs about the same as an RTX 5090 (32 GB, 575 W) and an RTX PRO 4500 (32 GB, 200 W) about CHF 1,900 to 3,200 less (4,475 to 4,780 against 6,670 to 7,717); for inference the GeForce card has lost its price advantage. Their relative speed was not measured in the sources read.
- Nothing officially announced justifies waiting: RTX 50 Super and RTX 60 are rumours with conflicting dates, and a 24 GB Super card would not change the picture for models above 32 GB.

### Gaps
- No second independent Swiss price source (digitec, brack, toppreise) could be read; Swiss prices rest on alternate.ch and Brentford only.
- RTX PRO 5500 (84 GB): no Swiss price found.
- Power draw of Radeon AI PRO R9700 and Arc Pro B60/B65: manufacturer pages not reachable (amd.com returned 503).
- Measured LLM speed of RTX PRO 4500 and RTX PRO 5000 Blackwell: no benchmark page opened.

## 2. NVIDIA DGX Spark and OEM siblings; DGX Station

### Takeaway
A 128 GB DGX Spark class machine costs CHF 6,400 to 8,300 in Switzerland today (US list price raised to USD 6,950 on 2 Oct 2026, from USD 3,999 at launch); it is Linux only, slow in single-stream generation (about 12 tokens/s on a dense 27B model, 23 tokens/s on a 120B mixture-of-experts model) but strong in prompt processing and batched serving. The DGX Station (GB300) is outside the budget: indicative Swiss price from CHF 105,800.

### Cited Findings
Specification and software
- DGX Spark: GB10 (20 Arm cores, Blackwell GPU), 128 GB LPDDR5x unified memory, 273 GB/s, up to 4 TB NVMe, ConnectX-7 200 Gbps, 10 GbE, 240 W power supply, 150 x 150 x 50.5 mm, 1.2 kg; NVIDIA DGX OS (Ubuntu based) with NIM, PyTorch, Jupyter; a 64 GB option is sold only through OEM partners — [nvidia.com DGX Spark](https://www.nvidia.com/en-us/products/workstations/dgx-spark/)
- Clustering: "up to four systems" via ConnectX-7; two or three with a single QSFP cable, four need an external 200 GbE switch according to the FAQ (another section of the same page says four can be connected "directly in a ring") — [nvidia.com DGX Spark](https://www.nvidia.com/en-us/products/workstations/dgx-spark/)
- OEM systems with the same GB10: Acer Veriton GN100, ASUS Ascent GX10, Dell Pro Max with GB10, Gigabyte AI TOP ATOM, HP ZGX Nano, Lenovo ThinkStation PGX, MSI EdgeXpert — [nvidia.com DGX Spark](https://www.nvidia.com/en-us/products/workstations/dgx-spark/)

Price history (USD list)
- 128 GB model raised to USD 6,950 on Friday 2 Oct 2026, "nearly 75%" above the launch price of about USD 4,000; new 64 GB model about USD 4,999, through partners only; reason given: "skyrocketing memory prices" — [The Register, 2 Oct 2026](https://www.theregister.com/a/5300622)
- 64 GB partner systems from 23 Oct 2026 starting at USD 4,999; the author recommends one 128 GB node over two 64 GB nodes ("You want to scale up as much as you can, then scale out") — [ServeTheHome, 3 Oct 2026](https://servethehome.com/nvidia-dgx-spark-64gb-launched-and-big-128gb-gb10-price-increases)
- In July 2026 the Founders Edition cost USD 4,699 — [StorageReview, 6 Jul 2026](https://www.storagereview.com/review/amd-ryzen-ai-halo-review-a-dual-os-200b-parameter-desktop-takes-on-the-dgx-spark)

Swiss prices (alternate.ch, 19 results, 4 in stock)
- In stock: Dell Pro Max GB10 128 GB / 2 TB CHF 6,412; Gigabyte AI TOP ATOM 128 GB / 4 TB CHF 6,519; Dell Pro Max GB10 128 GB / 4 TB CHF 8,109; ASUS Ascent GX10 128 GB / 4 TB CHF 8,257 — [alternate.ch](https://www.alternate.ch/listing.xhtml?q=dgx+spark)
- Listed but not purchasable: NVIDIA DGX Spark Founders Edition 4 TB CHF 10,090; MSI EdgeXpert 4 TB CHF 6,587; HP ZGX Nano G1n 2 TB CHF 7,308; Lenovo ThinkStation PGX CHF 4,711 to 7,709 depending on model; ASUS Ascent GX10 1 TB CHF 5,363 — [alternate.ch](https://www.alternate.ch/listing.xhtml?q=dgx+spark)

Measured speed (single unit)
- Qwen3.8 27B, Q4_K_S, llama.cpp, Dell Pro Max GB10: generation 12.20 tokens/s at 4k context, 10.88 at 32k, 8.03 at 128k; prompt processing 812.60, 678.66 and 441.66 tokens/s (page updated 17 Aug 2026) — [hardware-corner](https://www.hardware-corner.net/qwen3-8-27b-hardware-tests/)
- vLLM, Nemotron-3-Super-120B-A12B NVFP4: decode 22.7 to 23.7 tokens/s, prefill 1,636 to 1,884 tokens/s on prompts of 1,834 to 7,234 tokens; loading the weights took 10 to 15 minutes by default, the first request after start about 25 s; the recipe caps concurrent sequences at 4; "dense models and high-concurrency serving" are described as less well suited (1 Jun 2026) — [vLLM blog](https://vllm.ai/blog/2026-06-01-vllm-dgx-spark)
- vLLM, Qwen3.6-35B-A3B NVFP4 with multi-token prediction on a Lenovo PGX: aggregate 100.8 tokens/s at 1 concurrent request, 252.2 at 4, 381.1 at 8, 547.1 at 16, 732.5 at 32 (forum user measurement, thread started 31 May 2026) — [NVIDIA developer forum](https://forums.developer.nvidia.com/t/benchmark-report-qwen3-6-35b-a3b-nvfp4-on-nvidia-dgx-spark-jetson-thor-blackwell-6000-pro/371810)

Clustering two units, measured
- Qwen3.8-27B NVFP4 with multi-token prediction, vLLM: one Spark 18.5 tokens/s, two Sparks (tensor parallel) 23.4 tokens/s at one request (+26%); SGLang with speculative decoding: 36.6 versus 51.8 tokens/s (+42%); study dated 24 Aug 2026 — [NVIDIA developer forum](https://forums.developer.nvidia.com/t/comprehensive-qwen3-8-27b-study-on-dgx-sparks-quantization-speculative-decoding-and-tp-dp-scaling/381102)
- Two Sparks with a 200 Gb cable against a Mac Studio M5 Ultra 256 GB: see section 7 — [MindStudio, 2 Oct 2026](https://www.mindstudio.ai/blog/m5-ultra-vs-dual-dgx-spark)

DGX Station
- GB300: one Blackwell Ultra GPU with 252 GB HBM3e plus 72-core Grace CPU with 496 GB LPDDR5X (748 GB coherent memory), 1,600 W, Ubuntu; the page shows no price and says "Sign up to be notified when DGX Station becomes available"; partners ASUS, Dell, Exxact, Gigabyte, HP, MSI, Supermicro; a "DGX Station for Windows" is listed as a separate product — [nvidia.com DGX Station](https://www.nvidia.com/en-us/products/workstations/dgx-station/); [nvidia.com DGX Spark](https://www.nvidia.com/en-us/products/workstations/dgx-spark/)
- Swiss indicative price: Supermicro-built "NVIDIA GB300 Grace Blackwell A294 AI System" CHF 105,800 incl. VAT, marked "On request" and as a non-binding guide price; a second variant from CHF 109,700 — [brentford A294](https://www.brentford.com/supermicro-gb300-grace-blackwell-a294-ai-system.html); [brentford.com](https://www.brentford.com/)

Related new product: RTX Spark (Windows on Arm)
- N1X chip: 20 Arm cores, Blackwell GPU with 6,144 CUDA cores, LPDDR5X with about 300 GB/s, up to 128 GB unified memory of which the GPU can use up to 96 GB; desktops need the 20-core chip and at least 64 GB; Microsoft Surface RTX Spark Dev Box USD 6,000 (17 Oct 2026) — [ServeTheHome](https://www.servethehome.com/nvidia-rtx-spark-n1x-launch-overview-nvidia-arms-windows/2/)
- First compact desktops from ASUS, Dell and MSI "available now", ASUS ProArt GR1X from USD 4,499 with 64 GB / 1 TB (18 Nov 2026) — [GadgetReview](https://www.gadgetreview.com/?p=431122)
- "The full CUDA and RTX stack is native to the platform"; legacy x86 software runs through emulation (1 Jun 2026) — [Tom's Hardware](https://www.tomshardware.com/laptops/nvidia-enters-the-windows-pc-market-with-rtx-spark)

### Inferences
- Two 128 GB GB10 systems cost CHF 12,800 to 16,500 in Switzerland (2 x 6,412 to 2 x 8,257, own arithmetic). The measured gain from the second unit on a model that already fits in one is modest (+26% to +42% single stream); the second unit pays off mainly for models between 128 and 256 GB or as a second independent server.
- Against an RTX PRO 6000 (CHF 14,500 to 15,400 for the card alone) a GB10 system is 2 to 4 times slower in batched serving (section 7: 1,545 vs 3,094, 499 vs 1,635 and 302 vs 1,184 tokens/s) but costs less than half as much as a complete PRO 6000 workstation (CHF 6,412 against CHF 17,390 upwards).

### Gaps
- NVIDIA's own Swiss marketplace page could not be read (503); no official CHF list price.
- Acer Veriton GN100: not listed at alternate.ch; no Swiss price.
- No Swiss price found for RTX Spark desktops or DGX Station for Windows.
- Tom's Hardware DGX Spark review pages could not be read (content truncated before the article body).

## 3. AMD Ryzen AI Max ("Strix Halo") 128 GB systems and the 2026 successor

### Takeaway
Strix Halo systems with 128 GB cost CHF 3,200 to 5,000 in Switzerland but are mostly out of stock; the 2026 refresh "Gorgon Halo" (Ryzen AI Max+ PRO 495) raises memory to 192 GB (Framework Desktop CHF 6,249) with almost unchanged speed. Single-stream generation is on a par with DGX Spark; prompt processing and batched serving are 2 to 4 times slower, and the software stack is less mature.

### Cited Findings
Swiss prices
- Framework Desktop (DIY edition, VAT included): Ryzen AI Max 385 / 32 GB CHF 1,169; Max+ 395 / 64 GB CHF 1,799; Max+ 395 / 128 GB CHF 3,169; all three marked out of stock ("Notify me") — [frame.work/ch](https://frame.work/ch/de/products/desktop-diy-amd-aimax300/configuration/new)
- Framework Desktop with Ryzen AI Max+ PRO 495 and 192 GB LPDDR5x-8533 (not upgradeable): CHF 6,249 incl. VAT; batches 1 and 2 shipped, batch 3 "Ships Dec"; currently marked out of stock — [frame.work/ch](https://frame.work/ch/de/products/desktop-diy-amd-aimax400/configuration/new)
- Zotac ZBOX Magnus EAMAX395C barebone with Ryzen AI Max+ 395 and 128 GB, no drive: CHF 4,514, in stock — [alternate.ch](https://www.alternate.ch/listing.xhtml?q=ryzen+ai+max)
- HP Z2 Mini G1a (Ryzen AI Max+ PRO 395): 128 GB / 2 TB CHF 5,003; 64 GB / 2 TB CHF 3,166; both not purchasable — [alternate.ch](https://www.alternate.ch/listing.xhtml?q=ryzen+ai+max)
- GMKtec EVO-X2 and Minisforum MS-S1: no results at alternate.ch — [alternate.ch GMKtec](https://www.alternate.ch/listing.xhtml?q=gmktec+evo-x2); [alternate.ch Minisforum](https://www.alternate.ch/listing.xhtml?q=minisforum+ms-s1)

AMD's own box and the successor
- AMD Ryzen AI Halo mini-PC: Ryzen AI Max+ PRO 395, 128 GB, 2 TB, USD 3,999 (heise estimates just under EUR 4,110 incl. VAT); available with Windows as well as Linux; whether it is sold in Europe is not stated; a version with Ryzen AI Max+ PRO 495, "presumably with 192 GB", is planned (21 May 2026) — [heise](https://www.heise.de/-11303070)
- Gorgon Halo refresh: top model +100 MHz CPU clock and NPU 55 instead of 50 TOPS; the 490 and 485 match their predecessors but officially support up to 192 GB — [heise](https://www.heise.de/-11303070)
- Framework lists four configurations: Max 385 / 32 GB, Max+ 395 / 64 GB, Max+ 395 / 128 GB, Max+ PRO 495 / 192 GB — [frame.work/ch](https://frame.work/ch/de/desktop)

Measured speed
- Qwen3-30B-A3B Q4_K_XL, llama.cpp, Strix Halo 128 GB: generation 85.11 tokens/s and prompt processing 755.14 tokens/s with Vulkan (RADV); 64 to 68 and about 650 tokens/s with ROCm; with a filled context of 130,560 tokens generation drops to 3.5 to 13.3 tokens/s and prompt processing to 11 to 51 tokens/s depending on backend — [kyuz0 strixhalo-homelab](https://raw.githubusercontent.com/kyuz0/strixhalo-homelab/HEAD/AI/llamacpp-performance.md)
- Prompt processing (512 tokens), llama.cpp: gpt-oss-120b MXFP4 773 (ROCm) to 790 (Vulkan) tokens/s; Llama 3.3 70B Q8 99 to 105 tokens/s; Qwen3-235B Q3 133 to 144 tokens/s; about 5 tokens/s generation for a 70B model (page updated 17 Oct 2025) — [hardware-corner](https://www.hardware-corner.net/strix-halo-llm-optimization/)
- vLLM serving, batch size 64, Ryzen AI Halo against DGX Spark (tokens/s): gpt-oss-120b balanced 222 vs 701, prefill-heavy 314 vs 2,760, decode-heavy 127 vs 305; Qwen3 Coder 30B A3B balanced 376 vs 729; gpt-oss-20b balanced 617 vs 1,917; conclusion "the Spark held a 2x to 4x throughput advantage in most scenarios at higher concurrency" (6 Jul 2026) — [StorageReview](https://www.storagereview.com/review/amd-ryzen-ai-halo-review-a-dual-os-200b-parameter-desktop-takes-on-the-dgx-spark)
- HP Z2 Mini G1a against DGX Spark: single-request generation "similar", Strix Halo narrowly ahead with Vulkan; time to first token 2 to 3 times longer at a 256-token prompt, gap growing with prompt length; QLoRA fine-tune of Llama 3.1 70B just over 50 minutes versus about 20; ROCm experience not "anywhere close to as seamless as on the Spark" (25 Dec 2025) — [The Register](https://www.theregister.com/2025/12/25/amd_strix_halo_nvidia_spark/)

### Inferences
- For a shared lab server Strix Halo is the weakest of the candidates under concurrent load; its strengths are price, x86, and the ability to run Windows. As a personal 128 to 192 GB experimentation box it is the cheapest route to large models.
- The Swiss Framework price of CHF 3,169 for 128 GB is far below every other 128 GB machine in these notes (GB10 from CHF 6,412) but the item is out of stock; whether it can actually be ordered at that price is open.

### Gaps
- Beelink GTR9 Pro, GMKtec EVO-X2, Minisforum MS-S1 Max: no Swiss price found.
- No measured benchmark of the Ryzen AI Max+ PRO 495 / 192 GB opened.
- Phoronix and HotHardware reviews of the Ryzen AI Halo returned 403; AMD's own pages returned 503.
- Availability of the AMD Ryzen AI Halo in Switzerland: not established.

## 4. Complete tower workstations in Switzerland: (a) 1x RTX 5090, (b) 2x RTX 5090, (c) 1x RTX PRO 6000 96 GB, (d) 2x RTX PRO 6000

### Takeaway
From the Swiss integrator Brentford, configured prices incl. VAT are about CHF 9,600 to 12,900 for one RTX 5090, CHF 19,200 to 19,600 for two, CHF 17,400 to 21,200 for one RTX PRO 6000 and CHF 31,900 to 36,200 for two, each with 64 GB RAM; memory upgrades add CHF 1,300 to 10,000. All four fit electrically on a Swiss 10 A socket (2,300 W), but dual 575 to 600 W cards are a machine-room device, not a desk device.

### Cited Findings
Brentford (Zug), configurator prices labelled "Inkl. MwSt.", delivery 7 to 10 days, 3 years warranty
- A280 Ryzen system, base CHF 4,500: Ryzen 9 9900X, 64 GB DDR5, RTX 5070 Ti, 1 TB NVMe, midi tower. Upgrades: RTX 5090 +5,100; RTX PRO 6000 Max-Q +12,890; RTX PRO 6000 WS +13,390; second card RTX PRO 6000 Max-Q +14,460 / WS +14,960; second RTX 5090 only with AIO cooling +9,160 "on request", requires big tower and 2200 W PSU; RAM 128 GB +1,290, 192 GB +1,470, 256 GB +3,590; PSU 1600 W +310, 2200 W +420; Windows 11 Pro +90; Ubuntu 26.04 LTS with CUDA Toolkit +70 — [brentford A280](https://www.brentford.com/brentford-a280-ryzen-ai-system.html)
- A282 Threadripper TRX50 system, base CHF 7,800: Threadripper 9960X (24 cores), 64 GB ECC DDR5, RTX 5070 Ti, 1 TB NVMe, big tower. Upgrades: RTX 5090 +5,100, second RTX 5090 +6,670; RTX PRO 6000 Max-Q +12,890 / WS +13,390, second +14,460 / +14,960; ECC RAM 128 GB +3,310, 256 GB +10,020, 384 GB +12,200, 512 GB +21,200; PSU 1600 W +310, 2200 W +420, 3000 W +710; Threadripper 9970X (32 cores) +990 — [brentford A282](https://www.brentford.com/brentford-a282-amd-trx50-ai-system.html)
- A291 Threadripper PRO WRX90 system, base CHF 8,600: Threadripper PRO 9955WX (16 cores), 64 GB ECC, same GPU and RAM surcharges; description: "4 x PNY NVIDIA RTX / RTX PRO GPUs oder 2 x NVIDIA GeForce RTX GPUs" — [brentford A291](https://www.brentford.com/brentford-a291-amd-wrx90-ai-system.html)
- The Brentford home page shows lower "from" prices for the same systems (A282 from 7,060, A291 from 7,740, A280 from 3,830) than the product pages; the product-page prices are used here — [brentford.com](https://www.brentford.com/)
- Brentford states that all prices are guide prices ("Richtpreise") because of the supply situation and that a binding quote must be requested — [brentford A294](https://www.brentford.com/supermicro-gb300-grace-blackwell-a294-ai-system.html)

Other Swiss complete systems
- Joule Performance "ASUS Agent Computer": Ryzen 9 9950X, RTX 5090, 64 GB DDR5-6000, 1 TB, Seasonic 1000 W, ASUS ProArt PA602 case: CHF 11,971 incl. VAT and delivery, 5 to 7 days, 3 years bring-in warranty — [Joule Performance](https://www.jouleperformance.com/ch_de/powered-by-asus-agent-computer-ryzen-9-9950x-rtx-5090-l1147524)
- Joule Performance, same line with Radeon AI PRO R9700 32 GB: CHF 5,706; with Arc Pro B70 32 GB: CHF 5,286; no system with RTX PRO 6000 among the six shown — [Joule Performance workstations](https://www.jouleperformance.com/ch_de/professional-category/workstation)
- ALTERNATE Custom Workstation "Apex AI": Threadripper PRO 9955WX, ASUS WRX90E-SAGE SE, 128 GB ECC DDR5 (8 x 16 GB), 1 TB, 1600 W Platinum PSU, from CHF 10,809.39 incl. VAT, in stock. The search listing names an RTX 5090 as GPU, the product page names a PNY RTX PRO 4500 Blackwell 32 GB — [alternate.ch listing](https://www.alternate.ch/listing.xhtml?q=alternate+custom+workstation); [alternate.ch product page](https://www.alternate.ch/ALTERNATE/Custom-Workstation-Apex-AI-PC-System/html/product/100203483)
- Dalco (Volketswil) offers Threadripper PRO workstations with 1 to 4 GPUs, price only on request — [dalco.ch workstations](https://www.dalco.ch/workstations/)
- Littlebit: workstation category empty on the day of access — [littlebit.ch](https://www.littlebit.ch/systems/workstation.html)

OEM towers
- Lenovo ThinkStation at alternate.ch: 90 results; the first 24 contain no P5, P7, P8 or PX tower; all current models shown are "not purchasable"; best-equipped tower shown: P3 Tower Gen 2 with Core Ultra 9 285K, 64 GB, RTX PRO 4000, CHF 4,991 — [alternate.ch](https://www.alternate.ch/listing.xhtml?q=thinkstation)
- Dell Pro Max Tower T2 at alternate.ch: 4 models, CHF 1,550 to 3,274, none with a large GPU, none purchasable — [alternate.ch](https://www.alternate.ch/listing.xhtml?q=dell+pro+max+tower)
- HP Z8 Fury: no results at alternate.ch — [alternate.ch](https://www.alternate.ch/listing.xhtml?q=hp+z8+fury)

Self-build parts (alternate.ch)
- Threadripper 9960X CHF 1,196, 9970X CHF 2,121, 9980X CHF 4,428, all in stock — [alternate.ch](https://www.alternate.ch/listing.xhtml?q=threadripper+9970x)
- 128 GB DDR5 registered ECC kit (4 x 32 GB, G.Skill) CHF 4,983, the only 128 GB kit in stock among the first 24; unbuffered 128 GB kits CHF 2,233 to 3,954, all not purchasable — [alternate.ch](https://www.alternate.ch/listing.xhtml?q=ddr5+128gb+kit)
- Power supplies of 1600 to 1650 W: CHF 187 to 298; none with 2000 W or more in the results — [alternate.ch](https://www.alternate.ch/listing.xhtml?q=netzteil+1600+watt&s=price_asc)

Power, socket, noise
- Swiss socket type 13: 250 V, 10 A; type 23: 250 V, 16 A (ESTI overview of plug system SN 441011, dated 28.09.2025) — [ESTI](https://www.esti.admin.ch/inhalte/Info_SN_441011_de-fr-it-en.pdf)
- Card power: RTX 5090 575 W; RTX PRO 6000 WS 600 W; RTX PRO 6000 Max-Q 300 W — [nvidia.com RTX 5090](https://www.nvidia.com/en-us/geforce/graphics-cards/50-series/rtx-5090/); [nvidia.com professional GPUs](https://www.nvidia.com/en-us/products/workstations/professional-desktop-gpus/)
- Puget Systems on dual RTX 5090 / RTX PRO 6000: "such a system can easily require 1500W for just the CPU and two video cards"; sold only as 5U rackmount with 2800 W supplies needing 200-240 V circuits; "we don't recommend trying to use them at your desk"; the fans "generate a lot of noise" (28 Oct 2025) — [Puget Systems](https://www.pugetsystems.com/blog/2025/10/28/our-approach-to-dual-geforce-rtx-5090-workstations/)
- Brentford: a third RTX 5090 is offered only with AIO water cooling and a 2200 W supply; no noise figures on any Brentford page, only "speziell leise Netzteile" and optional Noctua cooler — [brentford A291](https://www.brentford.com/brentford-a291-amd-wrx90-ai-system.html); [brentford A282](https://www.brentford.com/brentford-a282-amd-trx50-ai-system.html)
- DGX Spark 240 W supply; DGX Station 1,600 W — [nvidia.com DGX Spark](https://www.nvidia.com/en-us/products/workstations/dgx-spark/); [nvidia.com DGX Station](https://www.nvidia.com/en-us/products/workstations/dgx-station/)

### Inferences
Configured totals at Brentford (own arithmetic from the surcharges above, incl. VAT, 1 TB SSD, no operating system):

| Configuration | A280 (Ryzen 9, 64 GB) | A282 (Threadripper, 64 GB ECC) | A282 with 128 GB ECC |
|---|---|---|---|
| (a) 1x RTX 5090 | 9,600 | 12,900 | 16,210 |
| (b) 2x RTX 5090 | 19,180 incl. 2200 W PSU, on request, bigger case extra | 19,570 | 22,880 |
| (c) 1x RTX PRO 6000 Max-Q / WS | 17,390 / 17,890 | 20,690 / 21,190 | 24,000 / 24,500 |
| (d) 2x RTX PRO 6000 Max-Q / WS | 31,850 / 32,850 | 35,150 / 36,150 | 38,460 / 39,460 |

- On the A280, 128 GB of non-ECC RAM adds only CHF 1,290 (for example (c) WS with 128 GB: CHF 19,180; (d) Max-Q pair with 192 GB RAM: CHF 33,320). On the A282, 256 GB ECC adds CHF 10,020 (for example (d) WS pair: CHF 46,170). The WRX90 system A291 is CHF 800 above the A282 in every cell.
- Electrical load against the 2,300 W of a 10 A socket (230 V x 10 A, own calculation; card power from NVIDIA, CPU and system overhead assumed at 250 to 450 W, which is not sourced): (a) and (c) roughly 800 to 1,000 W; (b) and (d) with Workstation Edition cards roughly 1,500 to 1,700 W; (d) with two Max-Q cards about 900 to 1,100 W. All fit on one socket; (b) and (d-WS) leave little room for anything else on the same circuit and the circuit should not be shared with other heavy loads. The US problem (120 V) that forces Puget to 240 V does not arise at 230 V.
- For desk-side use, two RTX PRO 6000 Max-Q (2 x 300 W, blower) is the only dual-card variant that stays near single-card heat output; it is also CHF 1,000 cheaper than two WS cards. Its speed penalty versus the 600 W card was not measured in the sources read.
- Budget view: a CHF 50,000 budget covers a two-card RTX PRO 6000 workstation (192 GB GPU memory) at CHF 32,000 to 39,500 and leaves CHF 10,000 to 18,000; it does not cover that workstation plus a second comparable one.

### Gaps
- No Swiss price for a Lenovo ThinkStation P8/PX, HP Z6/Z8 or Dell Pro Max tower with RTX PRO 6000 or RTX 5090: the manufacturers' Swiss shops refused access or showed no configurations.
- Measured wall power and noise (dB) of any of the four configurations: not found. Fuse rating of typical Swiss office circuits: not researched.
- Self-build total: mainboard, case, cooler and SSD prices not collected.
- Whether the A280 (consumer AM5 board) runs two cards at reduced PCIe lane width: not stated on the page.

## 5. eGPU: enclosures, Swiss prices, measured penalty, practical limits, verdict

### Takeaway
The speed penalty of an external enclosure for LLM inference is small once the model sits in GPU memory (about 0 to 15%), so performance is not the argument against it. The arguments are cost and architecture: the enclosure saves nothing on the expensive part (the card), each card serves one laptop and one user, Windows cannot run vLLM natively, and hot-plug and corporate Thunderbolt security policies add fragility.

### Cited Findings
Products and Swiss prices
- alternate.ch, search "egpu" (13 results): Razer Core X V2 (Thunderbolt 5) CHF 339, not purchasable; Sonnet Breakaway Box 850T5 (Thunderbolt 5, 850 W) CHF 587, not purchasable; Sonnet Breakaway Box 750ex CHF 396, 7 to 11 working days; HighPoint RocketStor 8631C (PCIe 5.0 x16 external enclosure) CHF 1,269, 9 to 15 working days; Gigabyte AORUS RTX 5090 AI BOX (ready-made box with RTX 5090) CHF 11,733, not purchasable — [alternate.ch](https://www.alternate.ch/listing.xhtml?q=egpu)
- OCuLink at alternate.ch: only adapters and cables (for example DeLOCK M.2 to OCuLink CHF 34.29), no OCuLink dock — [alternate.ch](https://www.alternate.ch/listing.xhtml?q=oculink); ASUS ROG XG Mobile: no results — [alternate.ch](https://www.alternate.ch/listing.xhtml?q=xg+mobile)
- Razer Core X V2: Thunderbolt 5 (up to 80 Gbps), cards up to 4 slots, no power supply included (Razer recommends GPU wattage plus 230 W), 140 W laptop charging, from USD 349.99; requires Windows 10/11; not supported with Apple-silicon Macs; Linux is not mentioned — [razer.com](https://www.razer.com/gaming-egpus/razer-core-x-v2)
- Plugable TBT5-AI, marketed explicitly for local LLMs: Thunderbolt 5, integrated 850 W supply, the card connects via PCIe 4.0 x4, USD 599.95 (15 Mar 2026) — [TechRadar](https://www.techradar.com/pro/this-is-probably-the-most-powerful-external-gpu-enclosure-pluggables-tbt5-ai-is-the-first-one-that-explicitly-targets-local-llm-and-workstation-gpu)
- US prices of further enclosures: Sonnet Breakaway Box 850 T5 USD 599.99; Sonnet 750 eX (Thunderbolt 4) USD 399.99; AOOSTAR AG02 (USB4 and OCuLink, 800 W) USD 249 (5 Oct 2026) — [botmonster](https://botmonster.com/self-hosting/best-egpu-enclosures-linux-2026/)

Measured penalty
- Puget Systems, RTX 5090, llama.cpp (Phi-3 Mini Q4_K_M): prompt processing 13,435 to 14,595 tokens/s and generation 278 to 308 tokens/s across PCIe 5.0 x16 down to PCIe 3.0 x4 with no pattern; "bandwidth has little effect on AI performance"; caveat "our LLM benchmark is very small" (3 Jul 2025) — [Puget Systems](https://www.pugetsystems.com/labs/articles/impact-of-pcie-5-0-bandwidth-on-gpu-content-creation-performance/)
- Jeff Geerling, GPUs on a Raspberry Pi 5 over a single PCIe Gen 3 lane versus a desktop PC: 4x RTX A5000 on Llama 3 70B 11.83 versus 12 tokens/s; RTX 4090 on Qwen3 30B less than 5% slower; small models clearly slower on the Pi; mixed cards do not pool memory efficiently (20 Dec 2025) — [jeffgeerling.com](https://jeffgeerling.com/blog/2025/big-gpus-dont-need-big-pcs)
- botmonster (figures given without test protocol): RTX 5080 on Llama 3.1 70B Q4 reaches about 85% of internal throughput over Thunderbolt 4 and about 95% over Thunderbolt 5; PyTorch ResNet-50 training about 82% over Thunderbolt 5; enclosure adds 20 to 30 W idle — [botmonster](https://botmonster.com/self-hosting/best-egpu-enclosures-linux-2026/)
- Gaming test with RTX 5070 Ti in a Peladn Link S-3: Thunderbolt 5 "noticeably fewer frames per second" than OCuLink or the desktop; no percentages in the article — [Notebookcheck](https://www.notebookcheck.net/Thunderbolt-5-Peladn-Link-S-3-eGPU-performance-compared-with-OCuLink-and-native-desktop-system.1130786.0.html)

Practical limits
- NVIDIA Linux driver: eGPUs are supported, but "system stability when an eGPU is unplugged while in use (also known as 'hot-unplug') is not guaranteed" — [NVIDIA driver README](https://download.nvidia.com/XFree86/Linux-x86_64/580.95.05/README/egpu.html)
- Linux: kernel 6.14+ recommended for Thunderbolt 5; devices must be authorised with boltctl; OCuLink "does not support hot-plug, and few laptops have OCuLink ports" — [botmonster](https://botmonster.com/self-hosting/best-egpu-enclosures-linux-2026/)
- Windows security: Kernel DMA Protection treats Thunderbolt/USB4 devices "including graphics cards" as a DMA attack surface; peripherals whose drivers do not support DMA remapping are blocked until an authorised user signs in; administrators can set the policy "Enumeration policy for external devices incompatible with Kernel DMA Protection" to block such devices entirely (page updated 17 Nov 2026) — [Microsoft Learn](https://learn.microsoft.com/en-us/windows/security/hardware-security/kernel-dma-protection-for-thunderbolt)
- vLLM "does not support Windows natively" — [vLLM docs](https://docs.vllm.ai/en/latest/getting_started/installation/gpu.html)

### Inferences
- Cost comparison (own arithmetic from Swiss prices above): five laptops each with an enclosure and an RTX 5090 need five cards at CHF 7,717 = CHF 38,585 plus five enclosures and power supplies (about CHF 450 to 600 each), in total above CHF 40,000, and yield five isolated 32 GB islands that cannot run any model above about 30B parameters at 4-bit. For CHF 32,000 to 39,500 one workstation with two RTX PRO 6000 gives 192 GB shared by all five people through vLLM batching (section 7: about 1,800 tokens/s aggregate on a 120B model at 50 parallel requests on a single card).
- The ready-made Gigabyte AI BOX at CHF 11,733 costs about CHF 4,000 more than the bare card.
- An enclosure makes sense in one case only: a single developer who needs CUDA occasionally on a laptop that has no slot. For a shared lab the design is the wrong shape: the constraint is GPU memory and concurrent users, not the PCIe link.
- On centrally managed laptops in a public administration, Thunderbolt DMA policies are typically outside the user's control; an eGPU design therefore depends on an exemption from client security policy, a central Linux server does not.
- If Windows end devices are wanted, the alternative that needs no external card is an RTX Spark or Strix Halo class machine with unified memory (sections 2 and 3), or simply thin Windows clients talking to a central Linux inference server over the network.

### Gaps
- No rigorous, published llama.cpp or vLLM measurement of the same card internal versus Thunderbolt 5 versus OCuLink with prompt processing and generation reported separately was found; the 85/95% figures are from a blog without test protocol.
- Whether two enclosures on one host work reliably for LLM inference (multi-GPU over Thunderbolt): not found.
- Swiss prices and availability of ASUS ROG XG Mobile, Minisforum DEG1/DEG2, AOOSTAR AG02, Plugable TBT5-AI: not found. Gigabyte's product page for the AI BOX returned 403.
- Tom's Hardware article "OCuLink outpaces Thunderbolt 5 ... up to 14 percent slower" could not be read beyond the headline; the 14% figure is UNVERIFIED.

## 6. Memory and GPU prices: state of the shortage and outlook for 6 to 12 months

### Takeaway
The shortage is not over: TrendForce's base case of 27 November 2026 has DRAM contract prices still rising through 2027 with shrinking increments, flattening in the second half of 2027 and falling only from the first quarter of 2028; NAND (SSD) prices turn down from early 2027. Waiting 6 to 12 months is therefore unlikely to make memory-heavy hardware cheaper; only SSDs may ease.

### Cited Findings
- TrendForce, 27 Nov 2026: base case contract price increases narrow "progressively throughout 2027", potentially "leveling off in the second half of the year", and decline "across all product categories beginning in 1Q28"; bear case: decline begins in 4Q27; Chinese cloud providers began cutting server DRAM demand in early 4Q26 and North American providers "have largely absorbed" the freed supply — [TrendForce](https://www.trendforce.com/presscenter/news/20261127-13327.html)
- TrendForce, 25 Nov 2026: "DRAM supply to remain tight throughout 2027"; "The NAND Flash market is expected to enter a downward pricing cycle as supply continues to expand"; device prices for PCs and smartphones face upward pressure as low-cost memory inventories run out — [TrendForce](https://www.trendforce.com/presscenter/news/20261125-13321.html)
- TrendForce via I-Connect007, 19 Nov 2026: NAND contract prices forecast to fall 0 to 5% quarter on quarter in 1Q27, all categories in a downward cycle from 2Q27; 2027 NAND bit supply +25 to 30% — [I-Connect007](https://iconnect007.com/article/152454/nand-flash-prices-to-fall-in-2027-on-chinese-csp-order-cuts/152451/ein)
- TrendForce, 30 Sep 2026, forecast for 4Q26: conventional DRAM contract prices +10 to 15%, NAND +15 to 20% quarter on quarter; "the PC DRAM supply could decline in 2027 as more capacity shifts to server applications" — [TrendForce](https://www.trendforce.com/presscenter/news/20260930-13258.html)
- TrendForce News, 20 Oct 2026: DRAM contract prices rose roughly 80% in 2Q26 and roughly 40% in 3Q26; "Fourth-quarter DRAM contract prices are expected to rise about 20% quarter-on-quarter" — [TrendForce News](https://www.trendforce.com/news/2026/10/20/news-dram-prices-seen-rising-20-qoq-in-4q26-despite-slower-gains-ai-demand-tight-supply-support-outlook). This differs from the +10 to 15% of the 30 Sep press release and from the figures PCGH attributes to TrendForce (+90 to 95% in Q1, +58 to 63% in Q2, +13 to 18% in Q3 2026); the scope of each figure (product category) is not identical — [PCGH report](https://www.pcgameshardware.de/Geforce-RTX-5090-Grafikkarte-281029/Specials/Preis-6000-Euro-Kosten-BOM-Marge-Nvidia-Handel-1555831/)
- GDDR7: the 32 GB on an RTX 5090 (16 chips) cost about USD 320 at about USD 20 per chip, against an estimated USD 6 to 10 per chip before the crisis; NVIDIA raised its GPU-plus-memory kit price by about USD 300 on 13 May 2026 — [PCGH report](https://www.pcgameshardware.de/Geforce-RTX-5090-Grafikkarte-281029/Specials/Preis-6000-Euro-Kosten-BOM-Marge-Nvidia-Handel-1555831/)
- Swiss retail today: 128 GB DDR5 registered ECC kit CHF 4,983; 32 GB DDR5-6400 kit (2 x 16 GB) from CHF 492 — [alternate.ch 128 GB](https://www.alternate.ch/listing.xhtml?q=ddr5+128gb+kit); [alternate.ch](https://www.alternate.ch/listing.xhtml?q=ddr5+64gb+kit&s=price_asc)
- Integrator surcharges: 64 to 128 GB ECC +CHF 3,310; 64 to 256 GB ECC +CHF 10,020 — [brentford A282](https://www.brentford.com/brentford-a282-amd-trx50-ai-system.html)
- Complete systems follow: DGX Spark USD 3,999 at launch, USD 6,950 since 2 Oct 2026 — [The Register](https://www.theregister.com/a/5300622); ServeTheHome's lab bought 128 GB GB10 nodes "earlier in 2026 at around $3,000 each" — [ServeTheHome](https://servethehome.com/nvidia-dgx-spark-64gb-launched-and-big-128gb-gb10-price-increases)

### Inferences
- Buy now rather than wait, for everything whose price is driven by DRAM (GPUs with large memory, unified-memory boxes, system RAM): the most recent primary forecast sees no decline before 2028 in the base case and late 2027 at the earliest in the bear case. Storage is the exception; SSD capacity can be bought small now and extended in 2027.
- Configure system RAM sparingly: at CHF 3,300 for the step from 64 to 128 GB ECC and CHF 10,000 to 256 GB, RAM beyond what model loading needs is poor value; non-ECC consumer platforms are far cheaper per GB (128 GB +CHF 1,290 at Brentford A280).
- The price risk in the next months is upward as well as downward: Brentford marks its prices as non-binding guide prices, and many items at alternate.ch are listed but not purchasable.

### Gaps
- No TrendForce figure for 1Q27 DRAM contract prices was found on a primary page. The search-snippet figures "PC DRAM +13 to 18% in 4Q26" (attributed to 11 Nov 2026) and "4Q26 NAND forecast cut to 8 to 13%" are UNVERIFIED as to their exact scope.
- No dated heise or Tom's Hardware market article from November 2026 was opened.
- The TrendForce page of 25 Nov 2026 gives 2027 revenue figures (DRAM USD 1.15 trillion, +69%; NAND USD 419.3 billion, +29%) that were not cross-checked.

## 7. Benchmarks: tokens per second on the same models, comparison with Mac, multi-user throughput

### Takeaway
On models that fit, a single RTX 5090 or RTX PRO 6000 is 1.3 to 3 times faster in generation and 2 to 5 times faster in prompt processing than Apple's M5 Max, and 3 to 6 times faster in generation than a DGX Spark; unified-memory machines win only on capacity. Under concurrent load the gap widens: one RTX PRO 6000 delivers about 1,800 tokens/s aggregate on gpt-oss-120b at 50 parallel requests, a DGX Spark a few hundred, a Mac Studio M5 Ultra peaked at 66 tokens/s with four users in the one test found.

### Cited Findings
Same model on several machines (llama.cpp, single stream)
- Qwen3.8 27B, Q4_K_S (page updated 17 Aug 2026), prompt processing / generation in tokens/s — [hardware-corner](https://www.hardware-corner.net/qwen3-8-27b-hardware-tests/)

| Context | RTX 5090 32 GB | Apple M5 Max 128 GB | NVIDIA GB10 (Dell Pro Max) | RTX 4090 | RTX 3090 |
|---|---|---|---|---|---|
| 4k | 3,749.51 / 74.83 | 834.1 / 31.4 | 812.60 / 12.20 | 2,962.59 / 46.16 | 1,308.05 / 40.31 |
| 16k | 1,825.86 / 38.02 | 543.5 / 23.6 | 752.68 / 11.57 | 2,679.11 / 44.32 | 1,136.84 / 38.77 |
| 32k | 1,146.03 / 28.96 | 516.8 / 21.6 | 678.66 / 10.88 | 2,367.35 / 42.17 | 977.25 / 37.02 |
| 128k | 461.17 / 22.79 | not listed | 441.66 / 8.03 | not practical | not practical |

- Same page: memory use of this model rises from 18 GB at 4k to 26 GB at 128k and 34 GB at 256k context; on the RTX 5090 generation speed "drops noticeably with longer context" — [hardware-corner](https://www.hardware-corner.net/qwen3-8-27b-hardware-tests/)
- Apple M5 Max (MLX) against RTX PRO 6000 and RTX 5090 (11 Mar 2026), prompt processing / generation in tokens/s — [hardware-corner](https://www.hardware-corner.net/m5-max-local-llm-benchmarks-20261233/)

| Model, context | M5 Max | RTX PRO 6000 | RTX 5090 |
|---|---|---|---|
| Qwen3.5-122B-A10B 4-bit, 4K | 881 / 65.9 | 3,055 / 98.4 | does not fit |
| Qwen3.5-122B-A10B 4-bit, 32K | 1,068 / 54.9 | 2,582 / 91.3 | does not fit |
| gpt-oss-120B, 4K | 1,325 / 87.9 | 6,512 / 221.3 | does not fit |
| gpt-oss-120B, 32K | 2,537 / 64.5 | 5,000 / 178.5 | does not fit |
| Qwen3.5-27B distilled 6-bit, 4K | 811 / 23.6 | not tested | 2,884 / 49.1 |
| Qwen3.5-27B distilled 6-bit, 32K | 591 / 14.9 | not tested | 2,297 / 44.7 |

- RTX 5090 against RTX PRO 6000 on models that fit both, 16K context, generation tokens/s: Qwen3 32B 50.92 vs 45.72; gpt-oss 20B 249.19 vs 237.92; prompt processing 2,077 vs 2,374 and 7,168 vs 7,479. Only the RTX PRO 6000 runs Llama 3.3 70B (28.24), gpt-oss 120B (182.23), GLM 4.5 Air 106B (82.87) and Mistral Large 123B (17.73 tokens/s) (page updated 9 Dec 2025) — [hardware-corner GPU ranking](https://www.hardware-corner.net/gpu-ranking-local-llm/)
- gpt-oss-120B on one RTX PRO 6000 with Flash Attention: 148.17 tokens/s generation and 3,526.76 tokens/s prompt processing at 12k context; 83.03 and 2,259.66 at 131k; 62 to 67 GB memory used — [hardware-corner](https://www.hardware-corner.net/guides/rtx-pro-6000-gpt-oss-120b-performance/)
- Two RTX PRO 6000 (192 GB), MiniMax-M2.7 230B at 4-bit (MXFP4): 108.27 tokens/s generation and 3,294 tokens/s prompt processing at 4k; 72.71 and 1,948 at 32k; 34.26 and 457 at 128k; 129 to 161 GB memory used; one card cannot hold the model (16 Apr 2026) — [hardware-corner](https://www.hardware-corner.net/what-hardware-minimax-m2-7/)
- Strix Halo: Qwen3-30B-A3B Q4 85 tokens/s generation, 755 tokens/s prompt processing — [kyuz0 strixhalo-homelab](https://raw.githubusercontent.com/kyuz0/strixhalo-homelab/HEAD/AI/llamacpp-performance.md); for comparison the RTX 5090 reaches 141.63 and 4,669 tokens/s on Qwen3 30B at 16K in a different test set-up — [hardware-corner GPU ranking](https://www.hardware-corner.net/gpu-ranking-local-llm/)

Mac Studio against DGX Spark, same source
- Mac Studio M5 Ultra (256 GB, about USD 12,300) against one GB10 system, both with llama.cpp, Qwen 3.8 27B, agentic benchmark AgentPerf-Local: the Mac finishes "in just under half the time" and uses about 16% less energy; a pair of GB10 systems is put at USD 15,000 to 20,000 (10 Nov 2026) — [Tom's Hardware](https://www.tomshardware.com/tech-industry/artificial-intelligence/going-deep-on-local-ai-performance-with-apples-mac-studio-with-m5-ultra-inference-engine-recipes-mandatory-for-bigger-models-as-mlx-stack-matures)
- Mac Studio M5 Ultra 256 GB against two clustered DGX Spark (vLLM), DeepSeek V4 Flash 4-bit: single-user generation about 34 to 38 tokens/s on both, 53 tokens/s on the Mac with MLX; a 32,000-token prompt takes about 17 s on the Sparks and 44 to 50 s on the Mac; with 4 concurrent users the Mac delivers about 66 tokens/s in total, with 8 users 46, while the Sparks "kept rising" (no figures given) (2 Oct 2026) — [MindStudio](https://www.mindstudio.ai/blog/m5-ultra-vs-dual-dgx-spark)

Several simultaneous users (vLLM-style batching)
- One RTX PRO 6000, vLLM, 50 concurrent requests (100 tokens in, 600 out): gpt-oss-120b 1,778.77 tokens/s total, median time to first token 342 ms; gpt-oss-20b 4,378.39; Qwen3-14B 2,034.38; Qwen3-VL-32B 929.20; at 300 concurrent requests an 8B model reaches 8,990 tokens/s (page updated 22 Oct 2026) — [DatabaseMart](https://www.databasemart.com/blog/vllm-gpu-benchmark-pro6000)
- Same harness on three NVIDIA devices, Qwen3.6-35B-A3B NVFP4, vLLM, at most 4 requests in flight, total tokens/s: prompt-heavy RTX PRO 6000 3,094 / DGX Spark 1,545; balanced 1,635 / 499; decode-heavy 1,184 / 302 (31 May 2026) — [NVIDIA developer forum](https://forums.developer.nvidia.com/t/benchmark-report-qwen3-6-35b-a3b-nvfp4-on-nvidia-dgx-spark-jetson-thor-blackwell-6000-pro/371810)
- DGX Spark against Ryzen AI Halo, vLLM, batch 64: 701 vs 222 tokens/s on gpt-oss-120b (balanced), 2,760 vs 314 (prefill-heavy) — [StorageReview](https://www.storagereview.com/review/amd-ryzen-ai-halo-review-a-dual-os-200b-parameter-desktop-takes-on-the-dgx-spark)
- RTX 5090 against RTX PRO 6000, vLLM, Qwen3-Coder-30B AWQ, 8K context: about 4,570 vs 8,425 tokens/s (factor 1.8); secondary summary of CloudRift tests, concurrency level not stated (16 Jun 2026) — [VRLA Tech](https://vrlatech.com/gpu-benchmark-ai-llm-2026/)
- Four Intel Arc Pro B70, vLLM, 50 concurrent requests, Qwen 3.5 27B: about 369 tokens/s output against 348 for four RTX 3090 (Level1Techs test as reported) — [hardware-corner](https://www.hardware-corner.net/intel-arc-b70-llm-gpu-march-31/)

### Inferences
- Speed ranking for a model that fits everywhere (27B to 35B class): RTX 5090 ≈ RTX PRO 6000 > M5 Max (about 40% of the RTX generation speed at short context, about 20 to 45% of the prompt-processing speed) > Strix Halo ≈ DGX Spark in generation, with DGX Spark ahead of Strix Halo in prompt processing.
- For 100B-class models the RTX PRO 6000 is the only single card that fits them and is about 2.5 times faster than the M5 Max in generation and 2 to 5 times in prompt processing (gpt-oss-120B). For 200B-class models two RTX PRO 6000 still give more than 100 tokens/s at short context.
- For five people sharing one server, aggregate throughput matters more than single-stream speed. On the evidence above a single RTX PRO 6000 serves a 120B model to dozens of parallel requests with sub-second first token; a DGX Spark reaches a quarter to a half of the card's throughput in the one same-harness test and a Mac Studio falls off beyond about four users. Mac numbers here come from one blog test and should be weighed accordingly.
- The RTX 5090's 32 GB is a real limit for current models: at 128k context even a 27B model needs 26 GB, and generation slows to under 30 tokens/s from 32k context in the Qwen3.8 test (the same card held 69 tokens/s at 32k on the older Qwen3.6 27B, so the drop is model-specific).

### Gaps
- No source was found that measured a Mac Studio (M3 Ultra, M4 Max or M5 Ultra) and an RTX 5090 / RTX PRO 6000 on the same model; the only direct Apple-versus-RTX data are for the M5 Max.
- No single source covers RTX 5090, RTX PRO 6000, DGX Spark, Strix Halo and Mac on one current model; the tables combine different test set-ups and must not be read as one benchmark.
- Tom's Hardware pages with DGX Spark, Strix Halo and M4 Max tables could not be read; the M5 Ultra article was readable only up to its first benchmark section.
- vLLM throughput of a single RTX 5090 at defined concurrency: no primary measurement opened (a figure of 1,136 tokens/s at 8 users from a blog is UNVERIFIED).

## 8. Windows versus Linux

### Takeaway
For a shared inference server Linux is the practical choice: vLLM does not run natively on Windows, CUDA under WSL2 works but with documented restrictions, and a current test measured Ubuntu 4 to 27% faster than Windows on the same RTX 5090 workstation. Windows remains fine for single-user desktop tools and as a client.

### Cited Findings
- vLLM requirements: operating system Linux; "vLLM does not support Windows natively"; suggested workaround WSL with a compatible Linux distribution or a community fork; Python 3.11 to 3.14; NVIDIA GPUs with compute capability 7.5 or higher; Apple silicon only through the community plugin vLLM-Metal — [vLLM docs](https://docs.vllm.ai/en/latest/getting_started/installation/gpu.html)
- CUDA on WSL User Guide v13.5 (last updated 2 Nov 2026): requires WSL 2 on Windows 11 or Windows 10 21H2+; known limitations: "NVML (nvidia-smi) does not support all the queries yet" (GPU utilisation and active compute processes missing), pinned system memory is limited and "some deep learning training workloads may exceed this limit and fail", "Concurrent CPU/GPU access is not supported", with Docker and several GPUs only "--gpus all" works — [NVIDIA CUDA on WSL guide](https://docs.nvidia.com/cuda/wsl-user-guide/index.html)
- Ubuntu against Windows on the same workstation (Ryzen 7 9850X3D, RTX 5090 plus RTX 5080), vLLM 0.30.0, medians of five runs: Qwen3.8 27B NVFP4 on the RTX 5090 48.43 (Windows) vs 55.76 tokens/s (Ubuntu), +15.1%; DeepSeek R1 Distill 32B on both cards +4.0%; Llama 3.3 70B AWQ on both cards 24.31 vs 30.79, +26.7%; AI inference index 111.3 with Windows = 100; the article does not state whether the Windows runs used WSL2 (9 Oct 2026) — [HWBusters p. 4](https://hwbusters.com/systems/rtx-5090-rtx-5080-ubuntu-windows-ai-rendering-workstation/4/); [HWBusters p. 9](https://hwbusters.com/systems/rtx-5090-rtx-5080-ubuntu-windows-ai-rendering-workstation/9/)
- Platform lock-in by device: DGX Spark ships with NVIDIA DGX OS (Ubuntu based) — [nvidia.com](https://www.nvidia.com/en-us/products/workstations/dgx-spark/); the Ryzen AI Halo is offered with Windows as well as Linux — [heise](https://www.heise.de/-11303070); RTX Spark is the Windows-on-Arm variant with native CUDA — [Tom's Hardware](https://www.tomshardware.com/laptops/nvidia-enters-the-windows-pc-market-with-rtx-spark)
- Swiss integrator options: Windows 11 Pro +CHF 90, pre-installed Ubuntu 26.04 LTS with CUDA Toolkit +CHF 70 — [brentford A282](https://www.brentford.com/brentford-a282-amd-trx50-ai-system.html)
- AMD on Linux: ROCm needed source builds and forks in The Register's test; the author concludes "Nvidia still holds a meaningful lead on both hardware and software" — [The Register](https://www.theregister.com/2025/12/25/amd_strix_halo_nvidia_spark/)

### Inferences
- Run the inference server on Linux (Ubuntu LTS with CUDA, as offered pre-installed) and keep Windows on the users' machines as clients of an OpenAI-compatible endpoint. A Windows server would have to run vLLM inside WSL2 and inherit its monitoring and memory restrictions, with no benefit.
- This also removes the main motive for "Windows machines with external GPUs": the GPU does not need to be attached to the Windows machine at all.

### Gaps
- No controlled measurement of the same card under native Linux versus WSL2 with the same vLLM build was found. A Windows Central test reporting identical Ollama speed under WSL and native Windows could not be read (UNVERIFIED).
- Windows-on-Arm (RTX Spark) software maturity for LLM serving: no test found.
