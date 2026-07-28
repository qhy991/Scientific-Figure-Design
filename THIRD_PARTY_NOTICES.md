# Third-party notices

This repository bundles third-party SVG icons so the figure-authoring pipeline
works offline and produces portable editable Draw.io files.

## Icon inventory

| Bundled path | Upstream | Count | License |
| --- | --- | ---: | --- |
| `assets/paper-icons/library/lucide/` | [Lucide](https://github.com/lucide-icons/lucide) | 177 | ISC, with some Feather-derived icons under MIT |
| `assets/paper-icons/library/tabler/` | [Tabler Icons](https://github.com/tabler/tabler-icons) | 131 | MIT |
| `assets/paper-icons/library/phosphor/` | [Phosphor Icons](https://github.com/phosphor-icons/core) | 114 | MIT |
| `assets/paper-icons/library/duotone/` | [Phosphor Icons](https://github.com/phosphor-icons/core) | 51 | MIT |
| `assets/paper-icons/library/brand/` | [Lobe Icons](https://github.com/lobehub/lobe-icons) | 39 | MIT for SVG assets |
| `assets/paper-icons/library/fetched/` | [Lucide](https://github.com/lucide-icons/lucide) | 32 | ISC |

The imported 512-icon collection and its curation are derived from
[Mizar77/ml-paper-icons](https://github.com/Mizar77/ml-paper-icons), whose
original scripts, gallery, curation, and documentation are MIT licensed.

The complete upstream license notices are preserved in:

- `assets/paper-icons/LICENSE`
- `assets/paper-icons/THIRD_PARTY_LICENSES.md`
- `assets/paper-icons/library/license-manifest.json`

The 37 project-original icons under `assets/paper-icons/library/svg/` are
released under this repository's MIT license. Their PNG renderings are provided
for preview and compatibility; SVG remains the preferred source.

## Brand and trademark notice

Brand logo SVG code is redistributed under the Lobe Icons MIT license, but the
logos and names remain trademarks of their respective owners. The software
license does not grant trademark rights.

Use a brand logo only for accurate academic identification or comparison:

- do not imply endorsement or affiliation;
- preserve the official colors encoded in the catalog;
- follow the owner's brand guidance where applicable;
- prefer a neutral text label or generic academic icon when identification does
  not require the logo.

## Example figures

Editable examples sourced from
[qhy991/KerSor](https://github.com/qhy991/KerSor) and
[qhy991/Agents-Native-Engine](https://github.com/qhy991/Agents-Native-Engine)
are contributed by the repository owner and released under this repository's
MIT license. Any third-party names or logos visible inside an example remain
the property of their respective owners.

## Related workflow inspiration (not redistributed)

The reference-guided redraw workflow, semantic composite-element guidance, and
connector-routing audit were informed by the public repository
[QIANJINYDX/research-drawio-skill](https://github.com/QIANJINYDX/research-drawio-skill),
reviewed at commit `0fdd67f`. The implementation, tests, documentation, and
threshold profiles in this repository were authored independently. No source
code, images, examples, or other assets from that repository are included here.
