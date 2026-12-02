# The Quadre engine: a test corpus beyond our twelve shapes (research, 2026-11-06 PM, iMac, Fable)

**Why (David, 2026-11-06, after Phase A0):** "we need to get more data. There must be repositories of objects that are
getting tested for remeshing for scientific and educational purposes. There probably is a large inventory of objects
that we could work with beyond what we've given as our test cases. I know we've spent time making sure that those
objects are uniquely qualified to test the limits, and I want us to keep them, but I also want us to see, like, is it
a numbers game? ... what is it that made Exocyte [Exoside] so good... there's so many variables that my guess is that
it's a numbers game." And the goal is now "better than Exoside", judged by "uniformity": "we want the shape of the
quads to be consistent"; density where needed is a separate question.

This note answers: what is out there, under what terms, what each source would test for us, and how a corpus run
would work. Design before code: nothing is downloaded or built yet. Sources checked today are listed at the end.

---

## 1. Is it a numbers game? What the record says

- Exoside's author, Maxime Rouca, built **ZRemesher** (ZBrush's auto-retopology), Decimation Master and UV Master at
  Pixologic before releasing Quad Remesher as a standalone in September 2019 ([exoside.com/company/about](https://exoside.com/company/about/),
  [CG Channel 2019](https://www.cgchannel.com/?p=106258)). So Quad Remesher 1.0 arrived with roughly a decade of ZBrush
  users' sculpts behind its engine: thousands of real artist meshes, the exact class we care about. That is the
  numbers game David describes, and it is why its robustness is ahead of any research code.
- The QuadWild authors (our current engine's family) ran their method over **all 10,000 Thingi10K models** and report
  "less than 0.5 % of the attempted cases" failed ([project page](https://vcg.isti.cnr.it/publication/2021/PNACT21),
  [quadmesh.cloud](https://www.quadmesh.cloud)). Research engines get tested wide too, on hobbyist and CAD shapes, not
  on sculpts.
- The newest learning-based work (TopGen, 2026) built **220,000** curated triangle-to-quad pairs from 1.3 million raw
  meshes, with QuadWild making the quads and "professional modelers" filtering them
  ([arXiv 2603.10606](https://arxiv.org/html/2603.10606v1)). Scale is the current answer to robustness everywhere.

So yes: the engine's quality on the twelve shapes comes from design (field, sizing, features), and its reliability on
the thousandth student mesh comes from having run on a thousand meshes first. We need both.

## 2. Sources, what each tests, and the terms

| source | what it is | size | terms | what it tests for us | how to get it | caveats |
|---|---|---|---|---|---|---|
| **Thingi10K** (Zhou & Jacobson 2016) | 10,000 3D-printing models from Thingiverse: CAD-ish parts, hobbyist sculpts, toys, brackets, thin walls, every genus | about 10K files, several GB | per-model licence (mostly Creative Commons variants); the loader code Apache-2.0 | robustness at scale: closed solids, thin walls, sharp features, high genus, degenerate triangles; the standard set in the quad-meshing literature | `pip install thingi10k` (pin 1.1.x or newer than the yanked 1.2.0), `thingi10k.init()`, then `thingi10k.dataset(closed=True, solid=True, num_components=1, self_intersecting=False, license='creative commons')`, `thingi10k.load_file(entry['file_path'])`; mirrors NYU Box, Hugging Face, Google Drive ([GitHub](https://github.com/Thingi10K/Thingi10K), [PyPI](https://pypi.org/project/thingi10k/)) | hobbyist meshes, not sculpts; check each model's licence before any public sheet |
| **QuadWild's results on all of Thingi10K** | the quad meshes QuadWild made for every Thingi10K model, plus a curated 300-mesh triangle set with its gallery | 3.1 GB zip (`thingi10k-quad-dataset.zip`), 172 MB zip (`300.zip`), direct links on [quadmesh.cloud](https://www.quadmesh.cloud) | not stated on the page (the inputs carry Thingi10K's per-model licences; the code is GPL-3.0) | **a free comparison column for 10,000 shapes against the engine we ship today**, and the "300" set is the field's hand-picked hard cases | two `curl` downloads | results from the 2021 build, "the code has slightly changed" since (their README) |
| **Keenan Crane's model repository** | the classic clean test models (spot the cow, blub the fish, bob, bunny variants) | a dozen files, small | spot and blub CC0; bob's licence not confirmed; Scotty3D set CC-BY 4.0 ([repository](https://www.cs.cmu.edu/~kmcrane/Projects/ModelRepository/)) | the shapes every paper shows, so our pictures can be compared with the literature; smooth organic forms | direct download | too clean to find bugs |
| **metriko's own bench models** (fertility, gargoyle, botijo, bimba, rolling stage, dancer, igea, spot, fandisk, bunny) | the models in metriko's README timing table | fertility ships in the submodule; the rest came from AIM@SHAPE | AIM@SHAPE: research and non-commercial only, many files no longer online ([mailing list 2021](https://web3d.org/pipermail/semantics-public_web3d.org/2021-June/000140.html)) | speed checks against the author's table | only fertility is in hand | not for public sheets |
| **Smithsonian Open Access 3D** | about 2,300 CC0 scans of sculptures, specimens, artefacts, machines; OBJ and glTF | 2,000+ models, tens of GB in full | **CC0** on the items so marked (check the label per item) ([CG Channel 2020](https://www.cgchannel.com/2020/03/get-2000-free-3d-models-from-the-smithsonian-collection/), [si.edu](https://si.edu/spotlight/openaccesshighlights/default)) | real scanned organic and hard-surface forms, the closest public thing to sculpts; results can be shown publicly | portal [3d.si.edu](https://3d.si.edu) with the Open Access filter, per-item downloads | scans arrive as big triangle soups: a test of S1's cleanup as much as of the engine |
| **Three D Scans** (Oliver Laric) | high-resolution scans of museum sculpture, anatomical casts, specimens | 134 files, 5.5 GB on the [Hugging Face mirror](https://huggingface.co/datasets/alecjacobson/threedscans) | the site gives no licence text (secondhand: "do whatever you want"); treat as unverified | dense organic sculpture at sculpt resolution (70 MB files), many non-manifold or with boundaries | `snapshot_download` from the mirror, or [threedscans.com](https://threedscans.com) one by one; a decimated set at [keijiro/ThreeDScans](https://github.com/keijiro/ThreeDScans) | S1 must survive raw scans; licence to confirm before any public use |
| **Blender Studio Human Base Meshes** | 17 character meshes (stylised and realistic, bodies and parts), the artist asset class exactly | one .blend | **CC0** ([CG Channel 2023](https://www.cgchannel.com/2023/06/download-blender-studios-free-human-base-meshes)) | the shapes students make: heads, hands, bodies; sculpt them up with Multires for high-poly inputs | blender.org asset bundle | base meshes are already clean quads; the test is remeshing a sculpted copy |
| Polish museums (1,000 scans), The Met (140 scans), Sketchfab's CC0 cultural heritage (1,700) | more scanned sculpture | thousands | mostly CC0 or CC-BY, per item ([CG Channel 2021](https://www.cgchannel.com/2021/04/get-1000-free-3d-models-of-objects-from-polish-museums/), [Sketchfab](https://sketchfab.com/blogs/community/sketchfab-launches-public-domain-dedication-for-3d-cultural-heritage/)) | same as Smithsonian | per-item downloads | manual harvesting |
| **Objaverse / Objaverse-XL** | 800K / 10M objects from Sketchfab and the web | huge | per-object licences declared by uploaders (figures differ between README versions: an older one lists about 3.5K CC0 and mostly CC-BY-NC; a newer one lists about 721K CC-BY); dataset ODC-By ([Hugging Face](https://huggingface.co/datasets/allenai/objaverse), [3DVF on its sourcing](https://3dvf.com/en/ai-this-massive-dataset-of-3d-objects-is-a-game-change-heres-why-it-may-include-some-of-your-3d-assets/)) | variety: game assets, characters, props | `objaverse` package | mixed quality, rights "as declared"; only a CC0/CC-BY, closed-manifold subset, and only for testing |
| **TopGen-220K** (2026) | 220K triangle-to-quad pairs with layouts and cross fields, QuadWild-made, hand-filtered | 220K | no public URL or licence found today; sources include ShapeNet, 3D-FUTURE, Objaverse-XL and "proprietary licensed sources" ([arXiv](https://arxiv.org/html/2603.10606v1)) | a reference for "what good looks like at scale" if released | not available | watch it; not usable now |
| ShapeNet, ModelNet | research datasets of CAD-ish models | large | research-only licences, mostly non-manifold meshes | little for us | | skip |
| **Our own bench** (the eleven shapes, the Goblin Armor, the student private key) | the shapes David chose to test the limits, with Exoside's results already on disk | 12 + students' | students' work by consent, named by code only | the eye's bench; the only Exoside comparison we run ourselves | in `ab_harness/work/` | keep as Tier 0 (David: "I want us to keep them") |

Metrics the field uses, for comparability with papers: number of singularities, Chamfer distance to the input,
average scaled Jacobian, angle and area distortion ([CrossGen](https://arxiv.org/html/2506.07020),
[TopGen](https://arxiv.org/html/2603.10606v1), [QuadGPT](https://arxiv.org/html/2509.21420v1)). Our ruler already
has poles, corner error, aspect, warp, loops off the form and three fidelity numbers; adding scaled Jacobian and
Chamfer costs little and lets our tables sit next to published ones. Note the limit of counts alone: a mesh with
"fewer singularities" can still cross every feature, as A0's pictures showed; David's eye and the loops-off-the-form
number stay the judges of flow.

## 3. The proposed corpus (tiers, not one pile)

- **Tier 0, the bench (12 shapes + students by code):** unchanged. Exoside's results are here and nowhere else. Every
  engine change runs the bench before and after, and David's blind picks come from here.
- **Tier 1, the thousand (Thingi10K subset):** closed, solid, one component, no self-intersections, Creative Commons,
  between about 5K and 2M triangles; roughly 1,000 to 2,000 models. Purpose: the pass rate, the time, the failure bins.
  Comparison column for free: QuadWild's own result for each (the 3.1 GB set), i.e. the engine Quadre ships today.
- **Tier 2, the sculpt class (about 200):** Smithsonian CC0 scans (sculpture, figures, specimens), Three D Scans (once
  the licence is confirmed), Blender Studio base meshes sculpted up with Multires, plus any CC0 sculpts found. Purpose:
  the shapes students make, at sculpt resolution; results publishable where CC0.
- **Tier 3, the stress set (about 100):** the Thingi10K models QuadWild failed on (under 0.5 %, so about 50), the
  300-mesh hard-case set, raw scans with holes and non-manifold edges. Purpose: S1's cleanup and S10's plain-English
  failures; no engine change ships if it loses a Tier 3 case it used to pass.
- **Exoside on the corpus:** only on David's licensed install, driven headless by the harness's `run_exoside.py`, on a
  sample he chooses (30 to 50 shapes across the tiers), for internal comparison only. Its EULA is to be read before
  any public sheet shows its results on third-party models.

Disk: Thingi10K raw plus the QuadWild results plus a Smithsonian sample is on the order of 15 to 20 GB. **The iMac has
20 GB free (96 % full)**, so the corpus belongs on the external drive or the laptop, not on the iMac's system disk;
nothing is downloaded until that is decided. Location when it exists: `SOFTWARE/R&D/corpus/` (R&D is gitignored) or
the drive, with a manifest (`corpus.csv`: id, source, licence, triangles, closed, genus, tier).

## 4. The corpus runner (design, no code yet)

`bench/corpus_run.py` in the engine repo, plain Python plus the engine binaries, no Blender in the loop for Tier 1 to 3
(Blender's ruler stays for Tier 0):

1. For each manifest row: load, check closedness and components (reject with a reason, logged, never silently).
2. S1: `isotropic_remesh` to the working budget, under a time cap (PMP hung once today), with a fallback edge length.
3. Engine at three counts (2,000, 5,000, 15,000), both fields, each under `tl.sh`'s limit; the JSON report per run.
4. Validity: closed, all quads, no non-manifold or degenerate faces, Euler number equals the input's.
5. Light ruler without Blender: poles, corner error, aspect, scaled Jacobian, Chamfer to the input (a numpy port of
   the parts of `metrics.py` that do not need Blender's BVH; or Blender in batch for the fidelity numbers at the end).
6. One ledger per run (`corpus_<date>.csv` + a markdown summary): pass rate by tier, median and p95 time, poles per
   100 quads, failure bins keyed by the exception text (today's four stages are the first bins), and the shapes that
   changed verdict since the last run (regressions first).
7. Nightly or per change, on whichever Mac holds the corpus; a run on the thousand at about 20 s a shape is about
   six hours, so Tier 1 runs overnight and Tiers 0, 2, 3 run per change.

What the first full run will tell us: the base's real pass rate against QuadWild's 99.5 %, where the 0.5 % and ours
overlap, and how time scales with triangles, before S3 to S5 exist. That is the baseline every later phase is
measured against.

## 5. David's decisions

1. Which disk holds the corpus (external drive or laptop); then the downloads (Thingi10K, QuadWild's 3.1 GB results,
   a Smithsonian sample) go ahead under the standing OK for GitHub and PyPI downloads, plus these new hosts.
2. Exoside on a corpus sample with his licence (and whether its EULA allows showing those results beyond us).
3. The numeric "better than Exoside" proposed in the design doc, section 0.
4. Whether to write to the Three D Scans author for a licence statement before using the archive.

## Sources checked today

[QuadWild project page](https://vcg.isti.cnr.it/publication/2021/PNACT21) · [quadmesh.cloud](https://www.quadmesh.cloud) ·
[QuadWild on GitHub](https://github.com/nicopietroni/quadwild/) · [Thingi10K on GitHub](https://github.com/Thingi10K/Thingi10K) ·
[thingi10k on PyPI](https://pypi.org/project/thingi10k/) · [Thingi10K paper](https://arxiv.org/pdf/1605.04797) ·
[TopGen (arXiv 2603.10606)](https://arxiv.org/html/2603.10606v1) · [CrossGen](https://arxiv.org/html/2506.07020) ·
[NeurCross](https://arxiv.org/html/2405.13745v3) · [QuadGPT](https://arxiv.org/html/2509.21420v1) ·
[Keenan Crane's repository](https://www.cs.cmu.edu/~kmcrane/Projects/ModelRepository/) · [List of common 3D test models](https://en.wikipedia.org/wiki/List_of_common_3D_test_models) ·
[Three D Scans mirror on Hugging Face](https://huggingface.co/datasets/alecjacobson/threedscans) · [threedscans.com](https://threedscans.com) · [keijiro/ThreeDScans](https://github.com/keijiro/ThreeDScans) ·
[Smithsonian Open Access, CG Channel](https://www.cgchannel.com/2020/03/get-2000-free-3d-models-from-the-smithsonian-collection/) · [si.edu open access highlights](https://si.edu/spotlight/openaccesshighlights/default) ·
[Polish museums scans, CG Channel](https://www.cgchannel.com/2021/04/get-1000-free-3d-models-of-objects-from-polish-museums/) · [Sketchfab CC0 cultural heritage](https://sketchfab.com/blogs/community/sketchfab-launches-public-domain-dedication-for-3d-cultural-heritage/) ·
[Blender Studio Human Base Meshes, CG Channel](https://www.cgchannel.com/2023/06/download-blender-studios-free-human-base-meshes) ·
[Objaverse on Hugging Face](https://huggingface.co/datasets/allenai/objaverse) · [Objaverse-XL README](https://huggingface.co/datasets/allenai/objaverse-xl/raw/main/README.md) · [3DVF on Objaverse's sourcing](https://3dvf.com/en/ai-this-massive-dataset-of-3d-objects-is-a-game-change-heres-why-it-may-include-some-of-your-3d-assets/) ·
[AIM@SHAPE availability (2021 list post)](https://web3d.org/pipermail/semantics-public_web3d.org/2021-June/000140.html) ·
[Exoside, about](https://exoside.com/company/about/) · [CG Channel on Quad Remesher's 2019 release](https://www.cgchannel.com/?p=106258) · [Maxime Rouca, SideFX profile](https://www.sidefx.com/profile/maxime4/)
