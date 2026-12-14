# Đặc trưng chú ý trích trên Kaggle

Đây là đầu ra của bước tốn GPU duy nhất trong khóa luận: mỗi mẫu được đọc qua mô hình đọc (Qwen2.5 hoặc Sailor2) trên Tesla T4 của Kaggle, và tỷ lệ chú ý của từng lớp, từng đầu được lưu thành một dòng JSON trong `data/processed/`. Mọi con số ở Chương 6 và Chương 7 được tính từ các tệp này trên CPU.

Bản gốc vẫn nằm trong phần Output của từng notebook trên Kaggle. Các tệp nặng tổng cộng 7,02 GB nên không đưa vào Git; bảng dưới đây ghi mã băm SHA-256 của từng tệp, để bản tải từ Kaggle hay bản sao trên máy khác đều kiểm được là đúng đầu ra đã dùng (`python scripts/features_manifest.py verify`). Mỗi dòng chỉ chứa mã mẫu, nhãn và các con số theo lớp, theo đầu chú ý; không chứa văn bản của bộ dữ liệu.

Cột *Notebook* là notebook Kaggle có in mã trích này trong đầu ra đã lưu ở `notebooks/`.

| Bộ dữ liệu | Mã trích | Mô hình đọc | Chia đoạn | Cấu hình dùng | Notebook |
|---|---|---|---|---|---|
| vihallu | `8c49fc0417f1` | Qwen/Qwen2.5-7B-Instruct | sentence | `e02_lookback_vihallu.yaml`, `e03_chunk_sentence_vihallu.yaml`, `e12_ablation_vihallu.yaml` | `t22_chunk_aware_cau_t4.ipynb`, `t24_doi_chung_khong_chong_lan_t4.ipynb`, `t45c_e18_gop_theo_cau_t4.ipynb` |
| vihallu | `d08935b76502` | Qwen/Qwen2.5-7B-Instruct | token_window | `e04_chunk_window128_vihallu.yaml` | `t23_chunk_aware_cua_so_t4.ipynb` |
| vihallu | `dd4642b78817` | Qwen/Qwen2.5-7B-Instruct | token_window | `e04_chunk_window256_vihallu.yaml` | `t23_chunk_aware_cua_so_t4.ipynb` |
| vihallu | `3d1f6204fc98` | Qwen/Qwen2.5-7B-Instruct | token_window | `e04_chunk_window64_vihallu.yaml` | `t23_chunk_aware_cua_so_t4.ipynb` |
| vihallu | `10ea328414d4` | Qwen/Qwen2.5-7B-Instruct | token_window | `e05_control_window48_vihallu.yaml` | `t24_doi_chung_khong_chong_lan_t4.ipynb` |
| isedsc01 | `15ef31521fd6` | Qwen/Qwen2.5-7B-Instruct | sentence | `e06_localization_isedsc01.yaml`, `e07_baseline_lookback_isedsc01.yaml`, `e07_chunk_aware_isedsc01.yaml`, `e12_ablation_isedsc01.yaml` | `t25_dinh_vi_chu_y_t4.ipynb`, `t26_chunk_aware_ngu_canh_dai_t4.ipynb` |
| viwikifc_e08 | `16957fb67493` | Qwen/Qwen2.5-7B-Instruct | sentence | `e08_extrinsic_viwikifc.yaml` | `t27_bo_bang_chung_t4.ipynb` |
| vihallu | `f58b3bee5934` | sail/Sailor2-8B-SFT | sentence | `e13_baseline_lookback_sailor2.yaml`, `e13_sailor2_vihallu.yaml` | `t30_sailor2_t4.ipynb` |
| vihallu | `9e2b80984a73` | Qwen/Qwen2.5-1.5B-Instruct | sentence | `e14_baseline_lookback_qwen15b.yaml`, `e14_qwen15b_vihallu.yaml` | `t31_bac_thang_t4.ipynb` |
| vihallu | `8f77142aa220` | Qwen/Qwen2.5-3B-Instruct | sentence | `e14_baseline_lookback_qwen3b.yaml`, `e14_qwen3b_vihallu.yaml` | `t31_bac_thang_t4.ipynb` |
| viwikifc | `3c1a9a052afa` | Qwen/Qwen2.5-7B-Instruct | sentence | `e15_baseline_lookback_viwikifc.yaml`, `e15_chunk_viwikifc.yaml` | `t33_viwikifc_goc_t4.ipynb` |
| vifactcheck | `cdffb5c66735` | Qwen/Qwen2.5-7B-Instruct | sentence | `e17_baseline_lookback_vifactcheck.yaml`, `e17_chunk_vifactcheck.yaml` | `t41_e17_vifactcheck_t4.ipynb` |
| vihallu | `8d0bb26a198b` | Qwen/Qwen2.5-7B-Instruct | sentence | `e18_sentence_pooling_vihallu.yaml` | `t45c_e18_gop_theo_cau_t4.ipynb` |

## Từng tệp

| Tệp | Số mẫu | Dung lượng | SHA-256 |
|---|---|---|---|
| `vihallu_dev_8c49fc0417f1.jsonl` | 700 | 37 MB | `c87f7eb94866500077a179e924974e3e90f9990016bea09e9f4530c885af4743` |
| `vihallu_test_8c49fc0417f1.jsonl` | 700 | 37 MB | `1ee259aec35344bd6e7383af0d5c4776fae7e3cac0c2910ecaef949ff26cec84` |
| `vihallu_train_8c49fc0417f1.jsonl` | 5.600 | 294 MB | `07e45297c890291c0adad63398f05835f791ab93ff4435346bb4ba01dff1b63e` |
| `vihallu_dev_d08935b76502.jsonl` | 700 | 37 MB | `e32abcc9017f2a8c82b071f329cc4a55c5ccd61268eb82a749c720696bb88309` |
| `vihallu_train_d08935b76502.jsonl` | 5.600 | 295 MB | `061ec8acdf964145d7782650e6e43baae47754176d6a3edbf689bf87590d8176` |
| `vihallu_dev_dd4642b78817.jsonl` | 700 | 29 MB | `b0489846ce6699e26898927bdff13f3f89a91fb36d9d0cc6f09f2b4952c516ee` |
| `vihallu_train_dd4642b78817.jsonl` | 5.600 | 227 MB | `cb2f8184b4a3e1224c1a867fabc075b4da63eb06d64c17bdf9096c08d48d3c07` |
| `vihallu_dev_3d1f6204fc98.jsonl` | 700 | 37 MB | `65982549081c7894d467aea92bbf95ec2966d632ccb5877ca65c1822ba1a2f7b` |
| `vihallu_train_3d1f6204fc98.jsonl` | 5.600 | 296 MB | `e6e8ef24ae236e8339d2a923d2492707be8b4e225a9f23c9918abf85935954b6` |
| `vihallu_dev_10ea328414d4.jsonl` | 700 | 37 MB | `e804c559fa149680455d64a7c7ff1b4d10ebe09a711631e6f274c046291eb606` |
| `vihallu_train_10ea328414d4.jsonl` | 5.600 | 296 MB | `3b22abfa7cb7defdb5618d07a84cd92c2ba4fdb2fcc6c047b4e5b31649bb3251` |
| `isedsc01_dev_15ef31521fd6.jsonl` | 3.646 | 198 MB | `213dd8a2351321bcf8f6dcdb04e65fed504fc067bc4e7dab0f3eaecce5aec5d3` |
| `isedsc01_test_15ef31521fd6.jsonl` | 3.646 | 198 MB | `0f5fb0dd720a46ca81a592fef1224dfb71636416ecb6f27f3398f3f3e8831a78` |
| `isedsc01_train_15ef31521fd6.jsonl` | 29.077 | 1.582 MB | `9becea8802eaa87bc7c90b5bc8d531a5eb42d536cab2716b28a43f75e8faac4c` |
| `viwikifc_e08_dev_16957fb67493.jsonl` | 3.672 | 198 MB | `24a03bb23d31c00d10de79dbdb1ca1586aa1055effac81b9b69f10947035fbfb` |
| `vihallu_dev_f58b3bee5934.jsonl` | 700 | 41 MB | `f52ef2430445063ea2d055bc7eca5d81448a5bbb5b6632b552b93f9d70ad2a62` |
| `vihallu_test_f58b3bee5934.jsonl` | 700 | 41 MB | `4bb70088f61cf103e1e8a7c251482521a153e10dd33e43f530cd0d89584643d1` |
| `vihallu_train_f58b3bee5934.jsonl` | 5.600 | 326 MB | `216eea7949967368cdf278be9c9bc17b4722b5414f0203702cfb4f92c2bf7fb8` |
| `vihallu_dev_9e2b80984a73.jsonl` | 700 | 17 MB | `cc8bfc64887eefa76bf0765d1f66c25fcfd327716a3cd1f080b9e7566b5b5f3e` |
| `vihallu_test_9e2b80984a73.jsonl` | 700 | 17 MB | `a98fba67e7c5761d179fba94b8370b26158dbb1dccf41c696cd7c56fdb2b1f9d` |
| `vihallu_train_9e2b80984a73.jsonl` | 5.600 | 132 MB | `83980773504b0422eaab3bba927683bf89ece9f767216c28dcda14bac56a6f2a` |
| `vihallu_dev_8f77142aa220.jsonl` | 700 | 28 MB | `b2950b2e34e80ad69a52dde5a32a2ab2dd5274c7c10065b6c3cce80be6359586` |
| `vihallu_test_8f77142aa220.jsonl` | 700 | 28 MB | `461485acad8a0c930e7b24f74f8cf2ac48e374a37d2d5e69f2732e5c66fb2d96` |
| `vihallu_train_8f77142aa220.jsonl` | 5.600 | 225 MB | `85bf86e5f317f7d7e66b460b08d900a93cebe17001148e9fe2c9c5eaaef41326` |
| `viwikifc_dev_3c1a9a052afa.jsonl` | 2.090 | 113 MB | `8710e5f92a4eaad2bc2afc895e2a0e83d5ad55170d52f879d19afcedc97ecaf6` |
| `viwikifc_test_3c1a9a052afa.jsonl` | 2.091 | 113 MB | `1c06dfff20871cd664a563fbb47a733071a10fca687976a7a0c6d1e8c750665d` |
| `viwikifc_train_3c1a9a052afa.jsonl` | 16.738 | 903 MB | `5aa9bfed5abaf4df5ea30b36617ca820d2506499fc5c55e388205974d942eaf1` |
| `vifactcheck_dev_cdffb5c66735.jsonl` | 723 | 39 MB | `805f2a907e5524b9123061e797df6b92118873d71cd6d5096b98f34de49cab9f` |
| `vifactcheck_test_cdffb5c66735.jsonl` | 1.447 | 79 MB | `f9494ed9f0effe2b5558c8be2beb289d58d3cc04be58a74ca623f8431cce05ad` |
| `vifactcheck_train_cdffb5c66735.jsonl` | 5.062 | 275 MB | `6064211f42645b88a8cd33f0196336ff6ff72743a89706ab504c62aab87eabf1` |
| `vihallu_dev_8d0bb26a198b.jsonl` | 700 | 84 MB | `9084ad37732902dc4ca838aa4622e1f376ca8acbcb4184bc0cbbbbbd8cac8a5d` |
| `vihallu_test_8d0bb26a198b.jsonl` | 700 | 85 MB | `052df4a6697f8ddde4c9d24bf3a4228d773b0fcefde073e612cb8f7bbdb6f129` |
| `vihallu_train_8d0bb26a198b.jsonl` | 5.600 | 674 MB | `2b1a5ad1a23b5c41f25f6f76e537e901af7b0abfe7a07ab73ce067ee891633d4` |
