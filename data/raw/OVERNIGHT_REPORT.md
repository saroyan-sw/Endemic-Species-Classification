# Overnight download report (2026-12-16)

| Step | Status |
| --- | --- |
| crypticbio | ok (9s) |
| speciesplus | ok (9s) |
| inat_metadata | ok (1s) |
| gbif | ok (17s) |
| inat_photos | ok (3024s) |
| models | ok (206s) |

## Details

```json
{
  "crypticbio": "Revision 79c741a758a01047062b2e1a961ef226aa978796; log at C:\\Users\\saroy\\Codes\\Endemic_Species\\data\\raw\\crypticbio\\download_log.json",
  "speciesplus": "5 records saved to data\\raw\\cites\\speciesplus_2026-12-16; missing: none",
  "inat_observations": {
    "Graptemys pearlensis": 147,
    "Graptemys gibbonsi": 80,
    "Graptemys ernsti": 130,
    "Graptemys pulchra": 299,
    "Graptemys barbouri": 170
  },
  "gbif": {
    "Graptemys pearlensis": {
      "records": 311,
      "with_images": 128
    },
    "Graptemys gibbonsi": {
      "records": 290,
      "with_images": 99
    },
    "Graptemys ernsti": {
      "records": 308,
      "with_images": 83
    },
    "Graptemys pulchra": {
      "records": 711,
      "with_images": 305
    },
    "Graptemys barbouri": {
      "records": 627,
      "with_images": 130
    }
  },
  "inat_photos": {
    "ok": 1025,
    "skipped_license": 389,
    "failed": 0,
    "already": 0
  },
  "models": {
    "bioclip-2": "imageomics/bioclip-2@2957b322090f9cb17ae72c71981c7218a28d81e0",
    "biocap": "imageomics/biocap@4e544d1d08781b6afee77bd7c1a85d04bd567d1b"
  }
}
```

Not downloaded automatically: cites.org PDFs (site blocks automated clients). Download manually into sources/: CoP19 Prop. 24, CAN-CITES Turtle Guide, SC71 Doc. 21.
