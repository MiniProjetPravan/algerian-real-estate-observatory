# Vendored frontend libraries

These local copies support dashboard use without CDN requests at runtime. Their original license texts are included alongside them.

| Library | Version | Download source | License |
|---|---|---|---|
| Chart.js UMD | 4.4.9 | [jsDelivr package](https://cdn.jsdelivr.net/npm/chart.js@4.4.9/dist/chart.umd.min.js) | MIT, `chartjs-LICENSE.txt` |
| Leaflet | 1.9.4 | [jsDelivr package](https://cdn.jsdelivr.net/npm/leaflet@1.9.4/dist/leaflet.js) (CSS and images from its same `dist/` directory) | BSD-2-Clause, `leaflet-LICENSE.txt` |

The dashboard's first-party JavaScript lives in `static/js/`. No npm build or frontend framework is used.
