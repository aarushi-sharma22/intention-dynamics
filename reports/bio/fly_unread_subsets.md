# The unread subsets' files and their hashes

Written by `scripts/bio/fly_unread_subsets.py` from the inventories, every file of
each unread subset hashed as bytes and not parsed, for L-06 and for any later lock on
them. The subsets and their claims are in `docs/bio/2026-11-30_fly_unread_subsets.md`.
Paths are from `data/raw/` on, and a Kim 2017 file is a member of the deposit's zip
archive named before the colon. Each hash line carries the secret scan's inline
allowlist pragma, as the v2 preregistration records its list's hash.

| dataset | subset | sessions | status | files | megabytes |
|---|---|---|---|---|---|
| Kim 2017 | behaviour | 10 | unread by any step | 40 | 2,045 |
| Kim 2017 | bump shifting | 13 | read, D-273 step 4, every session, and the note of 2 November 2026 on four sessions | 0 |  |
| Kim 2017 | control, no CsChrimson | 10 | read, D-273 step 4, every session, and the note of 2 November 2026 on one | 0 |  |
| Kim 2017 | dose-response | 9 | unread by any step | 27 | 1,418 |
| Kim 2017 | three-site power | 10 | read, D-273 step 4, every session, and the note of 2 November 2026 on one | 0 |  |
| Kim 2017 | two sites at once | 10 | unread by any step | 30 | 1,616 |
| Kim 2017 | two-site power | 11 | read, D-273 step 4, every session, and the note of 2 November 2026 on one | 0 |  |
| Kim 2017 | visual environments | 10 | read, D-273 step 4: the dark trials' phases for the read noise, and every volume's phase computed in memory for the session's floor, the bar and scene trials recorded nowhere | 0 |  |
| Kim 2017 | visual shifting | 10 | unread by any step | 40 | 1,360 |
| Kim 2019 | 4 objects with varying elevation over time | 10 | unread by any step | 20 | 945 |
| Kim 2019 | Control 1-bar: with CsChrimson, without visual stim | 10 | read, D-274 step 4 | 0 |  |
| Kim 2019 | Experimental group 1-bar: SS96 x 3 | 8 | read, D-274 step 4 | 0 |  |
| Kim 2019 | OFFSET04: Optogenetic bump shift with a natural scene | 10 | read, D-274 step 4, and its offsets in the inventory | 0 |  |
| Kim 2019 | OFFSET07: half ring remapping | 10 | read, D-274 step 4, and its offsets in the inventory | 0 |  |
| Kim 2019 | OFFSET07v2: 60d span only | 10 | read, D-274 step 4 | 0 |  |
| Kim 2019 | OFFSET07v4 60d with some testing begin in the stim domain | 10 | read, D-274 step 4 | 0 |  |
| Kim 2019 | OFFSET07v5, 180d with natural scene | 10 | read, D-274 step 4 | 0 |  |
| Kim 2019 | OFFSET08v3: Inverse mapping | 8 | unread by any step | 16 | 620 |
| Kim 2019 | OFFSET10 with not-reliable scenes (dense forest and bush) | 10 | unread by any step | 20 | 956 |
| Kim 2019 | OFFSET10: Janelia natural scenes | 10 | unread by any step | 20 | 647 |
| Kim 2019 | OFFSET12: 4-obj with different elevations, with two different orders | 10 | read, the inventory, D-274 step 3, which recorded the authors' deposited per-trial offsets of its 10 flies from OFFSET10_data.mat | 0 |  |
| Kim 2019 | Two-bar Without CsChrimson | 10 | read, D-274 step 4 | 0 |  |
| Kim 2019 | control: 1-bar Without CsChrimson | 10 | read, D-274 step 4 | 0 |  |
| Kim 2019 | opposite stim rotation direction | 6 | read, D-274 step 4 | 0 |  |

## Kim 2017, behaviour

| file | bytes | SHA-256 |
|---|---|---|
| `kim2017_scout/processed_2026-11-26/12._powerbox-behavior03.zip: 12. powerbox-behavior03/20170112_d_compact.mat` | 67,505,496 | `7abb00e2dbf97dee279d29afb3d7aac53a31423dc58e4187ee316f280cd4222c` <!-- pragma: allowlist secret --> |
| `kim2017_scout/processed_2026-11-26/12._powerbox-behavior03.zip: 12. powerbox-behavior03/bump_v1_ss96x3_20170112b_095726_behavior.mat` | 35,895,641 | `bad156f74f34fe064a47b334507d33d8b19979218d978aeac7b27cac0b7cb5b8` <!-- pragma: allowlist secret --> |
| `kim2017_scout/processed_2026-11-26/12._powerbox-behavior03.zip: 12. powerbox-behavior03/bump_v1_ss96x3_20170111a2_114401_imageStack.mat` | 29,548,753 | `d7dce24dc70c6c5763eb69a51b18253f9d8bd7b8ee143421a3e9b8a89e9ce1f1` <!-- pragma: allowlist secret --> |
| `kim2017_scout/processed_2026-11-26/12._powerbox-behavior03.zip: 12. powerbox-behavior03/20170112_a_compact.mat` | 67,490,583 | `1be1e4ccff2806efc845fd03898fbc1b6a78942cb5228b1e35f945a2e80e70dc` <!-- pragma: allowlist secret --> |
| `kim2017_scout/processed_2026-11-26/12._powerbox-behavior03.zip: 12. powerbox-behavior03/bump_v1_ss96x3_20161215b2_115212_imageStack.mat` | 26,047,501 | `6a3c3dbce475d0e42f0397be7d86f75be75bcc68515877d0541e4d43ea5a55c8` <!-- pragma: allowlist secret --> |
| `kim2017_scout/processed_2026-11-26/12._powerbox-behavior03.zip: 12. powerbox-behavior03/20170114_a_compact.mat` | 66,602,713 | `aaef7885a15d1d31f89988bebea78dbc859eeda0ba4636f380d06e0bfb3f5e05` <!-- pragma: allowlist secret --> |
| `kim2017_scout/processed_2026-11-26/12._powerbox-behavior03.zip: 12. powerbox-behavior03/20170113_a_compact.mat` | 67,675,117 | `4706167c46509aaf6810339138abad907441a04ee9123a0b29112820184eb2e5` <!-- pragma: allowlist secret --> |
| `kim2017_scout/processed_2026-11-26/12._powerbox-behavior03.zip: 12. powerbox-behavior03/bump_v1_ss96x3_20170112a_091757_behavior.mat` | 35,952,551 | `c136fe1cbec93ea5963825dadcd08e196afa81f38fdc5406a5e2381322a95d4a` <!-- pragma: allowlist secret --> |
| `kim2017_scout/processed_2026-11-26/12._powerbox-behavior03.zip: 12. powerbox-behavior03/bump_v1_ss96x3_20170111b_142621_behavior.mat` | 35,392,152 | `7339b51336e549bdae12e163b0f84f4d0ff77d70e3b3ac2980d6fee2ae29b460` <!-- pragma: allowlist secret --> |
| `kim2017_scout/processed_2026-11-26/12._powerbox-behavior03.zip: 12. powerbox-behavior03/20170113_a_Bayesian.mat` | 74,117,912 | `1b70b80d2ee705917405afb41c71607e0edc116faa6551d3ec4d9615c10686ee` <!-- pragma: allowlist secret --> |
| `kim2017_scout/processed_2026-11-26/12._powerbox-behavior03.zip: 12. powerbox-behavior03/20170112_a_Bayesian.mat` | 74,081,012 | `ba73742ff71021f145cc6a9cc96df91d9dde070544907e5a936b26f896a9916d` <!-- pragma: allowlist secret --> |
| `kim2017_scout/processed_2026-11-26/12._powerbox-behavior03.zip: 12. powerbox-behavior03/20161215_b2_compact.mat` | 38,322,869 | `7946bb20557004d74d734d184ecac9d70015c48fc5e6d25c936bdc496e1d1306` <!-- pragma: allowlist secret --> |
| `kim2017_scout/processed_2026-11-26/12._powerbox-behavior03.zip: 12. powerbox-behavior03/bump_v1_ss96x3_20170112d_134951_imageStack.mat` | 45,047,155 | `cdc7b0e3ccba4bc60d6965e1a34df55d50b15b3bd57c5fb4696c0ee18467673a` <!-- pragma: allowlist secret --> |
| `kim2017_scout/processed_2026-11-26/12._powerbox-behavior03.zip: 12. powerbox-behavior03/bump_v1_ss96x3_20170112b_095726_imageStack.mat` | 45,200,787 | `cc761a75c86427085b00490714f7e2d42f96b6ac6b87aaea51f73ace614d18d1` <!-- pragma: allowlist secret --> |
| `kim2017_scout/processed_2026-11-26/12._powerbox-behavior03.zip: 12. powerbox-behavior03/20170111_b_Bayesian.mat` | 73,349,752 | `9658b5559efc17b91e853afb1d31e0c04321bf5394a8b52631e5e21897ab7e3d` <!-- pragma: allowlist secret --> |
| `kim2017_scout/processed_2026-11-26/12._powerbox-behavior03.zip: 12. powerbox-behavior03/bump_v1_ss96x3_20161215e_161514_behavior.mat` | 36,122,843 | `bcb97102fe6a66a52d81aaf657cc6395b97da56144c8d5c1b368e1d37b564904` <!-- pragma: allowlist secret --> |
| `kim2017_scout/processed_2026-11-26/12._powerbox-behavior03.zip: 12. powerbox-behavior03/bump_v1_ss96x3_20170111c_161435_imageStack.mat` | 45,620,447 | `69605dcb894f9ec996d37c55a6ea6fb5fdb86ffe2db15c43b0d62e459ae3bd41` <!-- pragma: allowlist secret --> |
| `kim2017_scout/processed_2026-11-26/12._powerbox-behavior03.zip: 12. powerbox-behavior03/20161215_b2_Bayesian.mat` | 42,188,878 | `299508beb380ce57eb220d2582dc6c6e7ba132afea2e105a2487a1b7c7e92dd9` <!-- pragma: allowlist secret --> |
| `kim2017_scout/processed_2026-11-26/12._powerbox-behavior03.zip: 12. powerbox-behavior03/bump_v1_ss96x3_20170112d_134951_behavior.mat` | 36,037,628 | `a5dc38b8b3edd1e4f2eeba528e48b39716c59bd5ed962e84c9b00b79cd144084` <!-- pragma: allowlist secret --> |
| `kim2017_scout/processed_2026-11-26/12._powerbox-behavior03.zip: 12. powerbox-behavior03/bump_v1_ss96x3_20170111b_142621_imageStack.mat` | 45,831,510 | `993d986f6bbf975c730ee86c69494efe2e0b7ec0d14a29b02e84a2bbc2932952` <!-- pragma: allowlist secret --> |
| `kim2017_scout/processed_2026-11-26/12._powerbox-behavior03.zip: 12. powerbox-behavior03/bump_v1_ss96x3_20170113a_163338_imageStack.mat` | 45,652,895 | `5008b3c141f9b91388944eb98880cccecb76de50883b35084466554f9cc5ef27` <!-- pragma: allowlist secret --> |
| `kim2017_scout/processed_2026-11-26/12._powerbox-behavior03.zip: 12. powerbox-behavior03/20170111_c_Bayesian.mat` | 73,691,195 | `b04c8d26c92255e19f43c6c493516f0e50134e022e7073e6a538ab2cff9738f9` <!-- pragma: allowlist secret --> |
| `kim2017_scout/processed_2026-11-26/12._powerbox-behavior03.zip: 12. powerbox-behavior03/20170112_b_compact.mat` | 67,437,359 | `24721ff9636ae87119aaa4959ad1d1529fef4012c3fa49864234aad5814c6dda` <!-- pragma: allowlist secret --> |
| `kim2017_scout/processed_2026-11-26/12._powerbox-behavior03.zip: 12. powerbox-behavior03/bump_v1_ss96x3_20161215e_161514_imageStack.mat` | 46,371,812 | `1e0bb5d41346687a2864083e8814a7ee5380ddb959809784a42021047a8cf247` <!-- pragma: allowlist secret --> |
| `kim2017_scout/processed_2026-11-26/12._powerbox-behavior03.zip: 12. powerbox-behavior03/20170112_b_Bayesian.mat` | 72,772,958 | `4b26ce108ae509e6f57455d8973d9da62f1c7bd20d45e9d71810871695d346f7` <!-- pragma: allowlist secret --> |
| `kim2017_scout/processed_2026-11-26/12._powerbox-behavior03.zip: 12. powerbox-behavior03/20170112_d_Bayesian.mat` | 72,875,779 | `b602d951c3ad8e8d031b07a00f1dfe5e34d1730bc22aa55887f480c4d8dd08b8` <!-- pragma: allowlist secret --> |
| `kim2017_scout/processed_2026-11-26/12._powerbox-behavior03.zip: 12. powerbox-behavior03/bump_v1_ss96x3_20170114a_105419_imageStack.mat` | 44,948,079 | `0e49b7c03f5064c105ee96271e270180265eca999c187b1825907dd31a616871` <!-- pragma: allowlist secret --> |
| `kim2017_scout/processed_2026-11-26/12._powerbox-behavior03.zip: 12. powerbox-behavior03/bump_v1_ss96x3_20161215b2_115212_behavior.mat` | 20,183,204 | `a44cda859226ce5af2a75cb9bb5829b7c1d4b5f0ae7f4139b6cc1350fb6f6182` <!-- pragma: allowlist secret --> |
| `kim2017_scout/processed_2026-11-26/12._powerbox-behavior03.zip: 12. powerbox-behavior03/20170111_a2_Bayesian.mat` | 45,677,337 | `05b32c8447db263503b312312aac3f6f137d51684b18e53edfb22ed767b4afeb` <!-- pragma: allowlist secret --> |
| `kim2017_scout/processed_2026-11-26/12._powerbox-behavior03.zip: 12. powerbox-behavior03/20170111_b_compact.mat` | 67,579,130 | `5c4e21ba061013a7ea38020428c3a45c58f5f38332cef05ae7999369aa7ffe81` <!-- pragma: allowlist secret --> |
| `kim2017_scout/processed_2026-11-26/12._powerbox-behavior03.zip: 12. powerbox-behavior03/bump_v1_ss96x3_20170111c_161435_behavior.mat` | 35,762,445 | `507b565838c27d782021368e14c976811617d8bf51defd3ec0736f189ecd7ae4` <!-- pragma: allowlist secret --> |
| `kim2017_scout/processed_2026-11-26/12._powerbox-behavior03.zip: 12. powerbox-behavior03/bump_v1_ss96x3_20170114a_105419_behavior.mat` | 35,301,838 | `42d46bff5f13e3fbb2b900bdee62c82703962c6378d89a2b00f88e72ac92906a` <!-- pragma: allowlist secret --> |
| `kim2017_scout/processed_2026-11-26/12._powerbox-behavior03.zip: 12. powerbox-behavior03/20161215_e_compact.mat` | 68,890,855 | `2d3ec698c5e952cb8bca396d7ade4039c8873b520a17867f6a0e468ce3937f8b` <!-- pragma: allowlist secret --> |
| `kim2017_scout/processed_2026-11-26/12._powerbox-behavior03.zip: 12. powerbox-behavior03/bump_v1_ss96x3_20170111a2_114401_behavior.mat` | 21,345,480 | `22d7cc36378bf36d610b5d43832cbe68e5d365d4168e0d60cd55fc32b4b99b7d` <!-- pragma: allowlist secret --> |
| `kim2017_scout/processed_2026-11-26/12._powerbox-behavior03.zip: 12. powerbox-behavior03/bump_v1_ss96x3_20170113a_163338_behavior.mat` | 35,668,404 | `885df8232a640739e0911882d21839a13c421bcf64577e2a379c6ddb856cd8be` <!-- pragma: allowlist secret --> |
| `kim2017_scout/processed_2026-11-26/12._powerbox-behavior03.zip: 12. powerbox-behavior03/20161215_e_Bayesian.mat` | 75,174,003 | `357adbd7df383c66998cd8ae2e7bf0f7b186debcba370244090e55deaaf4312a` <!-- pragma: allowlist secret --> |
| `kim2017_scout/processed_2026-11-26/12._powerbox-behavior03.zip: 12. powerbox-behavior03/20170111_c_compact.mat` | 67,752,411 | `952f312c79ef3f2edd44b1c4802937e12bbd1d9210571262710b2520958ad462` <!-- pragma: allowlist secret --> |
| `kim2017_scout/processed_2026-11-26/12._powerbox-behavior03.zip: 12. powerbox-behavior03/20170114_a_Bayesian.mat` | 72,437,685 | `a2f923c24a33907e57292bb23a54eb0efa0fb89194f4f3742e6df79c4d85cb8b` <!-- pragma: allowlist secret --> |
| `kim2017_scout/processed_2026-11-26/12._powerbox-behavior03.zip: 12. powerbox-behavior03/bump_v1_ss96x3_20170112a_091757_imageStack.mat` | 45,184,826 | `6693f3e9453b8694e8ad6d2bfc170b18c80171da759c0a776b1dd2acc2d3dfbe` <!-- pragma: allowlist secret --> |
| `kim2017_scout/processed_2026-11-26/12._powerbox-behavior03.zip: 12. powerbox-behavior03/20170111_a2_compact.mat` | 42,066,041 | `1729254109ccbb639104939663a980c54922b55d71299c4e71063ae81a4d28d4` <!-- pragma: allowlist secret --> |

## Kim 2017, dose-response

| file | bytes | SHA-256 |
|---|---|---|
| `kim2017_scout/processed_2026-11-26/04._powerbox_bump_shifting.zip: 04. powerbox bump shifting/bump_v1_ss96xop6f_20160615b3_170340_behavior.mat` | 75,949,713 | `82acedd72ebb7ef80f147024219a373e4ff978120fd0f32a9dbe6fc84e456a09` <!-- pragma: allowlist secret --> |
| `kim2017_scout/processed_2026-11-26/04._powerbox_bump_shifting.zip: 04. powerbox bump shifting/20160613_b4_compact.mat` | 35,396,301 | `de4eb7f717ba683dfe6bca891491b67f5570501c492e30fe1815df1d4262312d` <!-- pragma: allowlist secret --> |
| `kim2017_scout/processed_2026-11-26/04._powerbox_bump_shifting.zip: 04. powerbox bump shifting/bump_v1_ss96xop6f_20160614d3_150747_behavior.mat` | 79,046,100 | `2e9858e3b27607004aef2aa7aa66f3f2784815d247d90d1868d05eceff66cae8` <!-- pragma: allowlist secret --> |
| `kim2017_scout/processed_2026-11-26/04._powerbox_bump_shifting.zip: 04. powerbox bump shifting/bump_v1_ss96xop6f_20160615d2_203748_imageStack.mat` | 33,649,438 | `2bddfe44ac6c0d3dcc56ba1733deaea01d68209d5603426cfeb37826bef36aea` <!-- pragma: allowlist secret --> |
| `kim2017_scout/processed_2026-11-26/04._powerbox_bump_shifting.zip: 04. powerbox bump shifting/bump_v1_ss96xop6f_20160615b3_170340_imageStack.mat` | 34,043,491 | `8cb874d69261fc956025f20f63c991545f9b2d8ac36b895ee7e3b307232051d1` <!-- pragma: allowlist secret --> |
| `kim2017_scout/processed_2026-11-26/04._powerbox_bump_shifting.zip: 04. powerbox bump shifting/bump_v1_ss96xop6f_20160614a3_094055_imageStack.mat` | 34,359,822 | `f56e89c385c40b009a3eefcd7288ff3cf4d08c6b6304340e5e213f205017795e` <!-- pragma: allowlist secret --> |
| `kim2017_scout/processed_2026-11-26/04._powerbox_bump_shifting.zip: 04. powerbox bump shifting/20160614_b3_compact.mat` | 62,268,600 | `c08dd824c9c7bd35f513c14d821fd78e4cac3ac6ea7fa08994ffc72ea50ecf4a` <!-- pragma: allowlist secret --> |
| `kim2017_scout/processed_2026-11-26/04._powerbox_bump_shifting.zip: 04. powerbox bump shifting/bump_v1_ss96xop6f_20160614d3_150747_imageStack.mat` | 36,009,892 | `c29923865659a07eb2ca4a0040d5395b9a98c5db358301b9ed4fd8d3899adfc7` <!-- pragma: allowlist secret --> |
| `kim2017_scout/processed_2026-11-26/04._powerbox_bump_shifting.zip: 04. powerbox bump shifting/20160614_c2_compact.mat` | 62,593,696 | `376071cc122fcdecccf8e73b8dffca22a40d68f5d4b9487ce44f00faf5c71e0a` <!-- pragma: allowlist secret --> |
| `kim2017_scout/processed_2026-11-26/04._powerbox_bump_shifting.zip: 04. powerbox bump shifting/bump_v1_ss96xop6f_20160613b4_134158_behavior.mat` | 52,471,340 | `58b159361c7790376c73c6c55419373d37c0b1aa9fe663e31b068f5f109966d0` <!-- pragma: allowlist secret --> |
| `kim2017_scout/processed_2026-11-26/04._powerbox_bump_shifting.zip: 04. powerbox bump shifting/20160615_d2_compact.mat` | 60,385,183 | `fad5812441953e35e016e46edfc485d87c917741639d52add52c2fb1b12a71bd` <!-- pragma: allowlist secret --> |
| `kim2017_scout/processed_2026-11-26/04._powerbox_bump_shifting.zip: 04. powerbox bump shifting/bump_v1_ss96xop6f_20160613b4_134158_imageStack.mat` | 35,121,259 | `a5ea17128934ba21220b4cf00dd06ac515ac4e1477ed8506bdb61669562342b5` <!-- pragma: allowlist secret --> |
| `kim2017_scout/processed_2026-11-26/04._powerbox_bump_shifting.zip: 04. powerbox bump shifting/20160614_d3_compact.mat` | 64,420,108 | `983aa5492f72002eccfa03b59e5e42d1c7b0d97cb88d9ca7da0a5f14a3cfe899` <!-- pragma: allowlist secret --> |
| `kim2017_scout/processed_2026-11-26/04._powerbox_bump_shifting.zip: 04. powerbox bump shifting/20160615_b3_compact.mat` | 61,097,105 | `ded2fb1e50005cf22d97494a97ff3ac450a3d86199b9b4b45c2dbdaa08d23cef` <!-- pragma: allowlist secret --> |
| `kim2017_scout/processed_2026-11-26/04._powerbox_bump_shifting.zip: 04. powerbox bump shifting/20160614_e3_compact.mat` | 64,269,134 | `bdebf1eb2fcd85cf6fa92741d2f895c653d4cfb624745ee18d9d90149bf98de1` <!-- pragma: allowlist secret --> |
| `kim2017_scout/processed_2026-11-26/04._powerbox_bump_shifting.zip: 04. powerbox bump shifting/bump_v1_ss96xop6f_20160614a3_094055_behavior.mat` | 53,221,062 | `04f74f54662208b124830461c893193901002e08695eac980e9f2a73dd42e7d1` <!-- pragma: allowlist secret --> |
| `kim2017_scout/processed_2026-11-26/04._powerbox_bump_shifting.zip: 04. powerbox bump shifting/bump_v1_ss96xop6f_20160615d2_203748_behavior.mat` | 75,682,381 | `e901bf01b51a55bef1d0bdad96ea656b33c582cd778c35a6837ded8a3dde1488` <!-- pragma: allowlist secret --> |
| `kim2017_scout/processed_2026-11-26/04._powerbox_bump_shifting.zip: 04. powerbox bump shifting/20160614_a3_compact.mat` | 35,201,121 | `d96e6303db24900f399bfc4164a945d3378b1dda9df05821c6808b02cdd610a8` <!-- pragma: allowlist secret --> |
| `kim2017_scout/processed_2026-11-26/04._powerbox_bump_shifting.zip: 04. powerbox bump shifting/20160613_a3_compact.mat` | 34,987,900 | `df78424bbab8e605a0603f76f0481d81d367700d549bd52de1a0bab125a8c0f6` <!-- pragma: allowlist secret --> |
| `kim2017_scout/processed_2026-11-26/04._powerbox_bump_shifting.zip: 04. powerbox bump shifting/bump_v1_ss96xop6f_20160613a3_105724_behavior.mat` | 52,516,140 | `1374bf97d66f900a34bc1a8b30ce7d1c984629a354209dd4846e476e6d1c4368` <!-- pragma: allowlist secret --> |
| `kim2017_scout/processed_2026-11-26/04._powerbox_bump_shifting.zip: 04. powerbox bump shifting/bump_v1_ss96xop6f_20160614b3_112459_imageStack.mat` | 34,676,730 | `2b8a99076fc311876b4dcdf0dd2cb67fb055d24b301034ca867e0c12c931cfbf` <!-- pragma: allowlist secret --> |
| `kim2017_scout/processed_2026-11-26/04._powerbox_bump_shifting.zip: 04. powerbox bump shifting/bump_v1_ss96xop6f_20160613a3_105724_imageStack.mat` | 34,717,273 | `0f3625e88cd633e6477dd89a27d0c738b2b4454bc4e9e967dfd945fa72d7bce0` <!-- pragma: allowlist secret --> |
| `kim2017_scout/processed_2026-11-26/04._powerbox_bump_shifting.zip: 04. powerbox bump shifting/bump_v1_ss96xop6f_20160614e3_183346_imageStack.mat` | 35,280,033 | `fb0bd03e1b93536eefc86c34517e1f191fdbd6b848a021eecb3fce840bedc8eb` <!-- pragma: allowlist secret --> |
| `kim2017_scout/processed_2026-11-26/04._powerbox_bump_shifting.zip: 04. powerbox bump shifting/bump_v1_ss96xop6f_20160614b3_112459_behavior.mat` | 77,245,533 | `967a644a46c19d5a36fcaec7916d26ebc7a2c85e62f7ed6cb3a04c237dc7f9c4` <!-- pragma: allowlist secret --> |
| `kim2017_scout/processed_2026-11-26/04._powerbox_bump_shifting.zip: 04. powerbox bump shifting/bump_v1_ss96xop6f_20160614c2_132737_behavior.mat` | 76,816,775 | `2df1f90bd9b50309db5daee06c31f10d67abf43d88ac07dd625563a162bdba4c` <!-- pragma: allowlist secret --> |
| `kim2017_scout/processed_2026-11-26/04._powerbox_bump_shifting.zip: 04. powerbox bump shifting/bump_v1_ss96xop6f_20160614e3_183346_behavior.mat` | 81,188,851 | `72d37a2770324c897cb6794814164d16c85c1cd42301f87b9d1c2998aba150a9` <!-- pragma: allowlist secret --> |
| `kim2017_scout/processed_2026-11-26/04._powerbox_bump_shifting.zip: 04. powerbox bump shifting/bump_v1_ss96xop6f_20160614c2_132737_imageStack.mat` | 35,371,339 | `8a53045534de4a0f1d16a6bf7d0002adb0bbc94b314ee147e334deed83d3bcb7` <!-- pragma: allowlist secret --> |

## Kim 2017, two sites at once

| file | bytes | SHA-256 |
|---|---|---|
| `kim2017_scout/processed_2026-11-26/04._powerbox_bump_shifting.zip: 04. powerbox bump shifting/20160615_b2_compact.mat` | 61,565,034 | `cf1f80dc8915e310fc176fac0440613d04a4f13d4be1efe8f87b6a0d744b6517` <!-- pragma: allowlist secret --> |
| `kim2017_scout/processed_2026-11-26/04._powerbox_bump_shifting.zip: 04. powerbox bump shifting/bump_v1_ss96xop6f_20160615b2_163557_behavior.mat` | 74,167,529 | `4edbe592721dede4afafe6392e13c0f23f48bfc0588b5d40b120b7801eca0e6b` <!-- pragma: allowlist secret --> |
| `kim2017_scout/processed_2026-11-26/04._powerbox_bump_shifting.zip: 04. powerbox bump shifting/20160614_f2_compact.mat` | 60,087,470 | `e3859853219143f50913626609f7ccb06f207bee8b37a23cbcb9deeb9b4ba9fa` <!-- pragma: allowlist secret --> |
| `kim2017_scout/processed_2026-11-26/04._powerbox_bump_shifting.zip: 04. powerbox bump shifting/bump_v1_ss96xop6f_20160614b2_110541_imageStack.mat` | 34,924,394 | `15db3465818a012145a6419972f3f2a232717c138b7ff75da35f520e02759cad` <!-- pragma: allowlist secret --> |
| `kim2017_scout/processed_2026-11-26/04._powerbox_bump_shifting.zip: 04. powerbox bump shifting/20160614_b2_compact.mat` | 61,393,195 | `1f8327c55dec24fabbcdc734de5320fafca0441949abed629131269f669f9222` <!-- pragma: allowlist secret --> |
| `kim2017_scout/processed_2026-11-26/04._powerbox_bump_shifting.zip: 04. powerbox bump shifting/bump_v1_ss96xop6f_20160614c_130221_behavior.mat` | 75,210,878 | `88b767c0dcd0ab123239a7b65e5e740e5ad58d16ca29e367d19c2069e98a2db6` <!-- pragma: allowlist secret --> |
| `kim2017_scout/processed_2026-11-26/04._powerbox_bump_shifting.zip: 04. powerbox bump shifting/bump_v1_ss96xop6f_20160614e2_175701_behavior.mat` | 79,045,985 | `9914c431874ef4b685189d4a2360eb8461a4fb2a4c8263fd7f3b510cc98aaa09` <!-- pragma: allowlist secret --> |
| `kim2017_scout/processed_2026-11-26/04._powerbox_bump_shifting.zip: 04. powerbox bump shifting/20160613_a2_compact.mat` | 35,355,528 | `b984306616d7aca3038e0cd9f58453469a57387c647393080506807cf1304097` <!-- pragma: allowlist secret --> |
| `kim2017_scout/processed_2026-11-26/04._powerbox_bump_shifting.zip: 04. powerbox bump shifting/bump_v1_ss96xop6f_20160613a2_103653_imageStack.mat` | 35,079,895 | `d9cf5a2bfe277e968314e39423b3b3684b9d1ff3c6f0515550fcabb2ecfc2053` <!-- pragma: allowlist secret --> |
| `kim2017_scout/processed_2026-11-26/04._powerbox_bump_shifting.zip: 04. powerbox bump shifting/bump_v1_ss96xop6f_20160614d2_144754_imageStack.mat` | 36,369,732 | `099f7a6da8a7f60d72f796f5b0a310149538ce4c69a25c3727b0d8be64d1ae86` <!-- pragma: allowlist secret --> |
| `kim2017_scout/processed_2026-11-26/04._powerbox_bump_shifting.zip: 04. powerbox bump shifting/bump_v1_ss96xop6f_20160614b2_110541_behavior.mat` | 75,019,992 | `10bc45311e5746fdae35074769f24690aa5e90a0d64a3136a0134b83e8d2bc6a` <!-- pragma: allowlist secret --> |
| `kim2017_scout/processed_2026-11-26/04._powerbox_bump_shifting.zip: 04. powerbox bump shifting/bump_v1_ss96xop6f_20160615b2_163557_imageStack.mat` | 35,831,734 | `cee472c0a001ce96ac39c6854e226a80db3ede9625e6997e077182a11cb0af4d` <!-- pragma: allowlist secret --> |
| `kim2017_scout/processed_2026-11-26/04._powerbox_bump_shifting.zip: 04. powerbox bump shifting/20160614_c_compact.mat` | 61,123,803 | `d0f1e9639cac11e9c0f1ceea5d18ec9031aaabd1f29dde98d1b305643c4b4d69` <!-- pragma: allowlist secret --> |
| `kim2017_scout/processed_2026-11-26/04._powerbox_bump_shifting.zip: 04. powerbox bump shifting/bump_v1_ss96xop6f_20160615a2_144935_behavior.mat` | 86,566,108 | `735f1883b2e68ceb7839a8ae94cc5e7b55b5421ffbb6b76cee8d15f51cb10d21` <!-- pragma: allowlist secret --> |
| `kim2017_scout/processed_2026-11-26/04._powerbox_bump_shifting.zip: 04. powerbox bump shifting/bump_v1_ss96xop6f_20160614f2_195324_imageStack.mat` | 34,351,631 | `d82e2d20510f2edd2f4c75d28282dfc12f9e1fce50b30b2c2f8a5255f4b3bdea` <!-- pragma: allowlist secret --> |
| `kim2017_scout/processed_2026-11-26/04._powerbox_bump_shifting.zip: 04. powerbox bump shifting/bump_v1_ss96xop6f_20160613a2_103653_behavior.mat` | 52,123,511 | `5171e421fdffd4fb6fa0dbe584684967a208ca32aa860190cf41c3cb8437215a` <!-- pragma: allowlist secret --> |
| `kim2017_scout/processed_2026-11-26/04._powerbox_bump_shifting.zip: 04. powerbox bump shifting/bump_v1_ss96xop6f_20160615a2_144935_imageStack.mat` | 34,770,170 | `8110574135472bf4a29c935191773a25fd5ad319615a362db2bf8a7fd7e24745` <!-- pragma: allowlist secret --> |
| `kim2017_scout/processed_2026-11-26/04._powerbox_bump_shifting.zip: 04. powerbox bump shifting/20160615_a2_compact.mat` | 66,873,695 | `753038b7f3a060e0473666bec3aaf88d971b001988506293a43029a278520051` <!-- pragma: allowlist secret --> |
| `kim2017_scout/processed_2026-11-26/04._powerbox_bump_shifting.zip: 04. powerbox bump shifting/20160614_d2_compact.mat` | 63,793,430 | `31e7723e380841990542b079c566d47c1a5437fc857210ba88f212906867f5e1` <!-- pragma: allowlist secret --> |
| `kim2017_scout/processed_2026-11-26/04._powerbox_bump_shifting.zip: 04. powerbox bump shifting/bump_v1_ss96xop6f_20160613b3_131944_behavior.mat` | 52,355,662 | `ba492ee1eef0d992b47187840bb8285088cfb06b42fddfd0e0aba99e53cca393` <!-- pragma: allowlist secret --> |
| `kim2017_scout/processed_2026-11-26/04._powerbox_bump_shifting.zip: 04. powerbox bump shifting/bump_v1_ss96xop6f_20160614a2_092011_behavior.mat` | 66,191,847 | `da6cb64ea2ad16762ec3f5f74e0175d66b5b3411b5274788ee0de9626fdf3571` <!-- pragma: allowlist secret --> |
| `kim2017_scout/processed_2026-11-26/04._powerbox_bump_shifting.zip: 04. powerbox bump shifting/20160614_a2_compact.mat` | 41,030,249 | `aea7e570cfd1b3fb2d10895ee354057f01d28d48a4ee623ceb553267978a7acb` <!-- pragma: allowlist secret --> |
| `kim2017_scout/processed_2026-11-26/04._powerbox_bump_shifting.zip: 04. powerbox bump shifting/bump_v1_ss96xop6f_20160614d2_144754_behavior.mat` | 78,072,276 | `b5330b2b0c79cda8cf75595d24f4e154a225002d4804a746098f595b4cdf4ce1` <!-- pragma: allowlist secret --> |
| `kim2017_scout/processed_2026-11-26/04._powerbox_bump_shifting.zip: 04. powerbox bump shifting/bump_v1_ss96xop6f_20160614e2_175701_imageStack.mat` | 35,331,133 | `fd5c199d4b0f29752b036410b2d2a7c4bfec46bc296e8ad6550902d28f54500d` <!-- pragma: allowlist secret --> |
| `kim2017_scout/processed_2026-11-26/04._powerbox_bump_shifting.zip: 04. powerbox bump shifting/bump_v1_ss96xop6f_20160614a2_092011_imageStack.mat` | 34,875,126 | `3682736cfe1709f75d9dbd0078b092facdb797e02f01bc15040b92a3b3783b9a` <!-- pragma: allowlist secret --> |
| `kim2017_scout/processed_2026-11-26/04._powerbox_bump_shifting.zip: 04. powerbox bump shifting/bump_v1_ss96xop6f_20160614c_130221_imageStack.mat` | 35,310,813 | `8cd96b84cab9167dab2850bf53453566c441cd8f914d9eb4523773baeccc5d08` <!-- pragma: allowlist secret --> |
| `kim2017_scout/processed_2026-11-26/04._powerbox_bump_shifting.zip: 04. powerbox bump shifting/bump_v1_ss96xop6f_20160614f2_195324_behavior.mat` | 74,366,816 | `53d1983e044b4259673e7f74c63cfc6f2519a3cdf1a8c22b60a9fcdb628ac804` <!-- pragma: allowlist secret --> |
| `kim2017_scout/processed_2026-11-26/04._powerbox_bump_shifting.zip: 04. powerbox bump shifting/bump_v1_ss96xop6f_20160613b3_131944_imageStack.mat` | 35,487,087 | `04077c3c29c350a9592f96018669cfc47b523b89409072ae18c81edf44cf8290` <!-- pragma: allowlist secret --> |
| `kim2017_scout/processed_2026-11-26/04._powerbox_bump_shifting.zip: 04. powerbox bump shifting/20160614_e2_compact.mat` | 63,319,395 | `4dfb137a40d79993bf2b98cb109b0e768426ac8483b4b8770d76e896a4f4d933` <!-- pragma: allowlist secret --> |
| `kim2017_scout/processed_2026-11-26/04._powerbox_bump_shifting.zip: 04. powerbox bump shifting/20160613_b3_compact.mat` | 35,779,054 | `57ac52453b815475bdce4f332d1a97ef39cf2ddc57118905a681ccb7dae7b0c8` <!-- pragma: allowlist secret --> |

## Kim 2017, visual shifting

| file | bytes | SHA-256 |
|---|---|---|
| `kim2017_scout/processed_2026-11-26/01._visual_environments.zip: 01. visual environments/20160719f_Bayes.mat` | 47,237,485 | `dc6687790d5dfd59c17477c0ccf2420b22a041d546f94aae08cdd25c5925b4ca` <!-- pragma: allowlist secret --> |
| `kim2017_scout/processed_2026-11-26/01._visual_environments.zip: 01. visual environments/v1_ss96xop6f_20160719d_204556.mat` | 25,460,974 | `4b2b58c37e782685900a3a0381656899d2fc5cca1299f4f5792a189ec9086074` <!-- pragma: allowlist secret --> |
| `kim2017_scout/processed_2026-11-26/01._visual_environments.zip: 01. visual environments/20160719d_Bayes.mat` | 47,291,846 | `75504bdc9f296104f55dedc70312eae9bccd76df5c7345250486c9dfc6025a8e` <!-- pragma: allowlist secret --> |
| `kim2017_scout/processed_2026-11-26/01._visual_environments.zip: 01. visual environments/20160719g_compact.mat` | 34,577,837 | `250cede0ea067fe1ab7b7ceafe1d797958e5f5389d09309595746ed1bcf45580` <!-- pragma: allowlist secret --> |
| `kim2017_scout/processed_2026-11-26/01._visual_environments.zip: 01. visual environments/20160719a_compact.mat` | 34,895,826 | `b029115b6cba21d075cad5c407b0e4e47ae5352669038cce3c8b315c888b9f52` <!-- pragma: allowlist secret --> |
| `kim2017_scout/processed_2026-11-26/01._visual_environments.zip: 01. visual environments/20160720b_Bayes.mat` | 48,573,825 | `12dc4a2196a2268451d247567bf2ecfe10686a9faf004862ac1df4da5eb73e6b` <!-- pragma: allowlist secret --> |
| `kim2017_scout/processed_2026-11-26/01._visual_environments.zip: 01. visual environments/v1_ss96xop6f_20160718b_232421.mat` | 25,465,041 | `b650946d8d7738aa2d24df648374aae0d7c34ec2acf973725602ce97fada2b99` <!-- pragma: allowlist secret --> |
| `kim2017_scout/processed_2026-11-26/01._visual_environments.zip: 01. visual environments/v1_ss96xop6f_20160720c_144522_for_R.mat` | 28,466,734 | `ac70650baea804eb7805bbc4f53adea78518e2ddc610fc6cc9f1dfb520339425` <!-- pragma: allowlist secret --> |
| `kim2017_scout/processed_2026-11-26/01._visual_environments.zip: 01. visual environments/20160720a_compact.mat` | 35,025,454 | `8e954666fd0437bed7a1dd0035b3d16875d9515553be793279f2728792a89195` <!-- pragma: allowlist secret --> |
| `kim2017_scout/processed_2026-11-26/01._visual_environments.zip: 01. visual environments/20160719g_Bayes.mat` | 48,011,506 | `ef8e859eceea74c2bbacfae7caf430d9fe6d78316501492a0050b89f043abd55` <!-- pragma: allowlist secret --> |
| `kim2017_scout/processed_2026-11-26/01._visual_environments.zip: 01. visual environments/v1_ss96xop6f_20160719g_232459.mat` | 25,344,055 | `d94da556a58ee0966b8b938a965cb8ede508744947bf58658041f3175d9f93c4` <!-- pragma: allowlist secret --> |
| `kim2017_scout/processed_2026-11-26/01._visual_environments.zip: 01. visual environments/v1_ss96xop6f_20160719f_223757_for_R.mat` | 28,403,439 | `2360885a79f9b9626f1a395f289be6c83548cfd1709b8b871073face97347878` <!-- pragma: allowlist secret --> |
| `kim2017_scout/processed_2026-11-26/01._visual_environments.zip: 01. visual environments/v1_ss96xop6f_20160718a_220255.mat` | 24,809,414 | `c753a5e8ba37b985dd3c5ded17b866e1a8568ebd7c9c7444600f80cecf1126dc` <!-- pragma: allowlist secret --> |
| `kim2017_scout/processed_2026-11-26/01._visual_environments.zip: 01. visual environments/v1_ss96xop6f_20160720a_121012_for_R.mat` | 28,568,342 | `94a93dcc3cac5ccda92b78815d5c915b8bc3400150984ee38ae1133ff013fd3e` <!-- pragma: allowlist secret --> |
| `kim2017_scout/processed_2026-11-26/01._visual_environments.zip: 01. visual environments/20160718a_compact.mat` | 34,023,621 | `072bda1a2abe880039e9e8b1e9ad82b955534b84af5c71866fdcaab77bb26349` <!-- pragma: allowlist secret --> |
| `kim2017_scout/processed_2026-11-26/01._visual_environments.zip: 01. visual environments/v1_ss96xop6f_20160720c_144522.mat` | 25,597,200 | `83640ecf4e2a5fb17073b4fa7858543dc3cea67d19c6e3ba4c51215c34f3fc0d` <!-- pragma: allowlist secret --> |
| `kim2017_scout/processed_2026-11-26/01._visual_environments.zip: 01. visual environments/v1_ss96xop6f_20160719a_175201.mat` | 25,231,076 | `7cf4583ab4e926f0ca669aba016267f8b7cdd3a8cb612497b797482b586ef11b` <!-- pragma: allowlist secret --> |
| `kim2017_scout/processed_2026-11-26/01._visual_environments.zip: 01. visual environments/20160720b_compact.mat` | 35,233,269 | `0ff33b1136d8e962c0aa41ed2185b92222f97e3bd47e06f1add8cf963606ff1a` <!-- pragma: allowlist secret --> |
| `kim2017_scout/processed_2026-11-26/01._visual_environments.zip: 01. visual environments/v1_ss96xop6f_20160719d_204556_for_R.mat` | 28,662,633 | `e012a28e6736066fc60d3e90b47436572f7d80bea1401993a2e727fae2f5e7c5` <!-- pragma: allowlist secret --> |
| `kim2017_scout/processed_2026-11-26/01._visual_environments.zip: 01. visual environments/20160719e_compact.mat` | 33,651,290 | `2a59ca2581142f3b4246ace4d8b48fcc62ab5a49c05f5dd28081c36cbdb339b1` <!-- pragma: allowlist secret --> |
| `kim2017_scout/processed_2026-11-26/01._visual_environments.zip: 01. visual environments/20160718a_Bayes.mat` | 47,116,741 | `d710a3e8ebfb1db27ec5a396b09a1329e672e3e2f83d8927bd176d82f5a58853` <!-- pragma: allowlist secret --> |
| `kim2017_scout/processed_2026-11-26/01._visual_environments.zip: 01. visual environments/20160719f_compact.mat` | 34,020,921 | `ccb6d2c850d3c289eacd41d121b3d9af8bfca2aacdcc07fcb932b4abebf9afc2` <!-- pragma: allowlist secret --> |
| `kim2017_scout/processed_2026-11-26/01._visual_environments.zip: 01. visual environments/v1_ss96xop6f_20160719g_232459_for_R.mat` | 28,552,206 | `28649dc1353d726fdc51e0f0a4b6bf547939b1c4727e5518353e9396507f59ec` <!-- pragma: allowlist secret --> |
| `kim2017_scout/processed_2026-11-26/01._visual_environments.zip: 01. visual environments/20160720a_Bayes.mat` | 48,428,504 | `90de6804715cfdf8a5ef5f779c2cf0a32273c1b712c13292c16509f8497bff01` <!-- pragma: allowlist secret --> |
| `kim2017_scout/processed_2026-11-26/01._visual_environments.zip: 01. visual environments/20160718b_compact.mat` | 34,202,008 | `20d42dbc8f6a9f617360382245b54b2bd744e31b58940da78d36b5652412fe65` <!-- pragma: allowlist secret --> |
| `kim2017_scout/processed_2026-11-26/01._visual_environments.zip: 01. visual environments/v1_ss96xop6f_20160719e_214712.mat` | 25,471,645 | `7cf3988ac2875a8a1328281ecc11b24ed677131f65758049247ba1c98c97474a` <!-- pragma: allowlist secret --> |
| `kim2017_scout/processed_2026-11-26/01._visual_environments.zip: 01. visual environments/20160719e_Bayes.mat` | 47,205,010 | `8c9438b4565035fe9730720b02521dcdc9207c371af1a3efdb4c1fe1780d35df` <!-- pragma: allowlist secret --> |
| `kim2017_scout/processed_2026-11-26/01._visual_environments.zip: 01. visual environments/v1_ss96xop6f_20160719a_175201_for_R.mat` | 27,773,296 | `2ecd81735f3d6b7f5256c15ec762bff3fd938b987fee9cced48cba7d126f4a6a` <!-- pragma: allowlist secret --> |
| `kim2017_scout/processed_2026-11-26/01._visual_environments.zip: 01. visual environments/v1_ss96xop6f_20160719e_214712_for_R.mat` | 27,337,117 | `1b9759fe0d9848cc0e69fb2874123ed4d380de22eb6165a2b85ff3ac6da50df5` <!-- pragma: allowlist secret --> |
| `kim2017_scout/processed_2026-11-26/01._visual_environments.zip: 01. visual environments/20160718b_Bayes.mat` | 47,714,034 | `68a29f7860bde85c146098eed2653b044430e35b273ddc2094e34412232034dd` <!-- pragma: allowlist secret --> |
| `kim2017_scout/processed_2026-11-26/01._visual_environments.zip: 01. visual environments/20160720c_Bayes.mat` | 48,282,118 | `30c71a34c72e26cbf017af5573ddb5a271e3dabebd5aa923069f25ca3767c623` <!-- pragma: allowlist secret --> |
| `kim2017_scout/processed_2026-11-26/01._visual_environments.zip: 01. visual environments/v1_ss96xop6f_20160720b_125257.mat` | 25,371,635 | `1df5a0adea0b0ec5a74f82266683e01af8cca856a89a68036387b2338d411ff1` <!-- pragma: allowlist secret --> |
| `kim2017_scout/processed_2026-11-26/01._visual_environments.zip: 01. visual environments/v1_ss96xop6f_20160718b_232421_for_R.mat` | 28,634,505 | `25a10257dce01e1aa355a1c40c8edba8582949cb509208184ee1d5465f652c13` <!-- pragma: allowlist secret --> |
| `kim2017_scout/processed_2026-11-26/01._visual_environments.zip: 01. visual environments/20160720c_compact.mat` | 34,787,322 | `2605661f929d26b7a71aee9c65d01d456daa9240ecff2e0695d5aee014b16613` <!-- pragma: allowlist secret --> |
| `kim2017_scout/processed_2026-11-26/01._visual_environments.zip: 01. visual environments/v1_ss96xop6f_20160718a_220255_for_R.mat` | 28,109,178 | `c036905c2290ad8ff019f5dd3f96e3d73a28943817323d9b794975a5c913feb4` <!-- pragma: allowlist secret --> |
| `kim2017_scout/processed_2026-11-26/01._visual_environments.zip: 01. visual environments/v1_ss96xop6f_20160719f_223757.mat` | 25,469,628 | `301f8523f56fe99e293d68cb5caeec7d86d3420f8e670b7d17fb049fd0440303` <!-- pragma: allowlist secret --> |
| `kim2017_scout/processed_2026-11-26/01._visual_environments.zip: 01. visual environments/v1_ss96xop6f_20160720a_121012.mat` | 25,420,328 | `15dd54c18b353fe04936044a74db51f90390874e5b0c3288dc18d62e96012af8` <!-- pragma: allowlist secret --> |
| `kim2017_scout/processed_2026-11-26/01._visual_environments.zip: 01. visual environments/20160719d_compact.mat` | 34,029,349 | `ff305eafc893f0da1405f9b3febbd6c18cf24e23b8ba3f291e91795c7b0c9ed6` <!-- pragma: allowlist secret --> |
| `kim2017_scout/processed_2026-11-26/01._visual_environments.zip: 01. visual environments/v1_ss96xop6f_20160720b_125257_for_R.mat` | 28,878,559 | `5791dd46377a98d4ee5deb6023e4a81170bd2c4d47f6bceca4bdc15a3fb1f8e7` <!-- pragma: allowlist secret --> |
| `kim2017_scout/processed_2026-11-26/01._visual_environments.zip: 01. visual environments/20160719a_Bayes.mat` | 48,219,591 | `6127a5641aa3ce68450bf4cb4878a595d3da5f6af1b391e3799d2dcae6b25685` <!-- pragma: allowlist secret --> |

## Kim 2019, 4 objects with varying elevation over time

| file | bytes | SHA-256 |
|---|---|---|
| `kim2019_scout/extracted/plasticity_pub/data/plasticity_pub/processed_data_sImageTimeStack/plasticity_ss96xop-3-C_20181128a_110234_for_R.mat` | 34,692,903 | `150a566cc89a0136bbee205e97afb87434720ef15c929fa0f79ada77b4c57947` <!-- pragma: allowlist secret --> |
| `kim2019_scout/extracted/plasticity_pub/data/plasticity_pub/processed_data_sImageTimeStack/plasticity_ss96xop-3-C_20181128a_110234.mat` | 58,796,302 | `2308e8130bc607be603716742baa0466d8057f54d2005b3e9f750d20d088a873` <!-- pragma: allowlist secret --> |
| `kim2019_scout/extracted/plasticity_pub/data/plasticity_pub/processed_data_sImageTimeStack/plasticity_ss96xop-3-C_20181128b_135952_for_R.mat` | 35,662,384 | `4b9d88d3e57a0d2f96aa767239d7d158c5e413246a6594ac09a1677943b0fa0e` <!-- pragma: allowlist secret --> |
| `kim2019_scout/extracted/plasticity_pub/data/plasticity_pub/processed_data_sImageTimeStack/plasticity_ss96xop-3-C_20181128b_135952.mat` | 58,991,274 | `a8bb4dd6258da427feced837a212abd86f51fd588c1f8924924a609091367e57` <!-- pragma: allowlist secret --> |
| `kim2019_scout/extracted/plasticity_pub/data/plasticity_pub/processed_data_sImageTimeStack/plasticity_ss96xop-3-C_20181128c_150120_for_R.mat` | 34,521,028 | `90045d0be183b5209e1a57a49cd90db368500a60c3330b30f57be1752b9e034b` <!-- pragma: allowlist secret --> |
| `kim2019_scout/extracted/plasticity_pub/data/plasticity_pub/processed_data_sImageTimeStack/plasticity_ss96xop-3-C_20181128c_150120.mat` | 59,175,164 | `b86766cd894f8389afccaf91c98a5e457cbc94078ed426f210b00444525b8d60` <!-- pragma: allowlist secret --> |
| `kim2019_scout/extracted/plasticity_pub/data/plasticity_pub/processed_data_sImageTimeStack/plasticity_ss96xop-3-C_20181128d_212331_for_R.mat` | 35,348,962 | `db8e8b4b0ede36cbad666c36c918daa6489c17d2833a203a599796fcd30b29fc` <!-- pragma: allowlist secret --> |
| `kim2019_scout/extracted/plasticity_pub/data/plasticity_pub/processed_data_sImageTimeStack/plasticity_ss96xop-3-C_20181128d_212331.mat` | 59,805,118 | `8e2452bf4afc31f7c6f1b6518bc58bbc3f2d7ce3c312d7bad392116595d61b5c` <!-- pragma: allowlist secret --> |
| `kim2019_scout/extracted/plasticity_pub/data/plasticity_pub/processed_data_sImageTimeStack/plasticity_ss96xop-3-C_20181128e_222100_for_R.mat` | 35,217,681 | `9e3f1a2239efa650580d7dd8cff32e7d1df7b188df5304170cdede4543d1cd3d` <!-- pragma: allowlist secret --> |
| `kim2019_scout/extracted/plasticity_pub/data/plasticity_pub/processed_data_sImageTimeStack/plasticity_ss96xop-3-C_20181128e_222100.mat` | 59,064,099 | `a639db1ec57e4ca63d634689a74a5ae33fcc071f32097ef45e4763abe22dc2ed` <!-- pragma: allowlist secret --> |
| `kim2019_scout/extracted/plasticity_pub/data/plasticity_pub/processed_data_sImageTimeStack/plasticity_ss96xop-3-C_20181128f_230501_for_R.mat` | 36,325,233 | `78b1b74617a825ae0f8f8656921edfc903ad137795902cede823b919fe5a53ac` <!-- pragma: allowlist secret --> |
| `kim2019_scout/extracted/plasticity_pub/data/plasticity_pub/processed_data_sImageTimeStack/plasticity_ss96xop-3-C_20181128f_230501.mat` | 59,151,563 | `b3bdce3665536333849fbf082ffbdaaa52550e8a43a18079a1a36221c7ee9f4b` <!-- pragma: allowlist secret --> |
| `kim2019_scout/extracted/plasticity_pub/data/plasticity_pub/processed_data_sImageTimeStack/plasticity_ss96xop-3-C_20181128g_235154_for_R.mat` | 34,888,849 | `97b28ad9301857a2951f2fe564d9626308a500626a9814756d122b129382a7bb` <!-- pragma: allowlist secret --> |
| `kim2019_scout/extracted/plasticity_pub/data/plasticity_pub/processed_data_sImageTimeStack/plasticity_ss96xop-3-C_20181128g_235154.mat` | 59,697,879 | `6ed5caea11b578a0f13b6cbcb106ca3846ad61e8ec739a43e9caa2640c111f9a` <!-- pragma: allowlist secret --> |
| `kim2019_scout/extracted/plasticity_pub/data/plasticity_pub/processed_data_sImageTimeStack/plasticity_ss96xop-3-C_20181129a_004239_for_R.mat` | 35,967,639 | `c4a5335f3fb496d2bf5e6e722e6beca9b735c6fb8491d0f88bc20674beec6cd6` <!-- pragma: allowlist secret --> |
| `kim2019_scout/extracted/plasticity_pub/data/plasticity_pub/processed_data_sImageTimeStack/plasticity_ss96xop-3-C_20181129a_004239.mat` | 59,096,877 | `e876e991fa29e412011e8b9bbfdfaaeb6aac83591541678dc65bcbfe396faafb` <!-- pragma: allowlist secret --> |
| `kim2019_scout/extracted/plasticity_pub/data/plasticity_pub/processed_data_sImageTimeStack/plasticity_ss96xop-3-C_20181129b_012701_for_R.mat` | 34,078,828 | `b46776f4ca32847345e585fdf124aefce992f933bd3230923041036dd4823247` <!-- pragma: allowlist secret --> |
| `kim2019_scout/extracted/plasticity_pub/data/plasticity_pub/processed_data_sImageTimeStack/plasticity_ss96xop-3-C_20181129b_012701.mat` | 59,281,842 | `3518027ff9aead829b8fea1c75f6154d25e53aef05c424386e38ba5273288b52` <!-- pragma: allowlist secret --> |
| `kim2019_scout/extracted/plasticity_pub/data/plasticity_pub/processed_data_sImageTimeStack/plasticity_ss96xop-3-C_20181129c_021141_for_R.mat` | 36,677,323 | `58456dc6f49ec9dd544f815e64622de4521808300791575209ba7036b43fc277` <!-- pragma: allowlist secret --> |
| `kim2019_scout/extracted/plasticity_pub/data/plasticity_pub/processed_data_sImageTimeStack/plasticity_ss96xop-3-C_20181129c_021141.mat` | 58,945,420 | `e31e486862ac6cec9ad5d4fa3c5944c898a258b873dd617d31d765a2f94f09de` <!-- pragma: allowlist secret --> |

## Kim 2019, OFFSET08v3: Inverse mapping

| file | bytes | SHA-256 |
|---|---|---|
| `kim2019_scout/extracted/plasticity_pub/data/plasticity_pub/processed_data_sImageTimeStack/plasticity_ss96xop-3-C_20181217a_141101_for_R.mat` | 27,708,337 | `69fc8cd4147f145f49c8e79d302563056a7b6f13f9939aa0e230e361bccf639e` <!-- pragma: allowlist secret --> |
| `kim2019_scout/extracted/plasticity_pub/data/plasticity_pub/processed_data_sImageTimeStack/plasticity_ss96xop-3-C_20181217a_141101.mat` | 44,810,381 | `3b9e0d4101f55d1b40c0d505be669fc231a76513e7a2a5c093642ada3c353048` <!-- pragma: allowlist secret --> |
| `kim2019_scout/extracted/plasticity_pub/data/plasticity_pub/processed_data_sImageTimeStack/plasticity_ss96xop-3-C_20181217b_162805_for_R.mat` | 27,390,297 | `9cc5adb4d0ee49aba92e9fe14613ddfea0926afdc553cf8a39910c4ae6129de6` <!-- pragma: allowlist secret --> |
| `kim2019_scout/extracted/plasticity_pub/data/plasticity_pub/processed_data_sImageTimeStack/plasticity_ss96xop-3-C_20181217b_162805.mat` | 45,206,183 | `6650478b20e158342fdc411153b1f527a733e0b36832370bcdbe0a814ce608bb` <!-- pragma: allowlist secret --> |
| `kim2019_scout/extracted/plasticity_pub/data/plasticity_pub/processed_data_sImageTimeStack/plasticity_ss96xop-3-C_20181218a_145718_for_R.mat` | 27,009,418 | `a34156e268d8218f6e20b988a89ad81f7ba2159d3104bcd862502f834afc0b22` <!-- pragma: allowlist secret --> |
| `kim2019_scout/extracted/plasticity_pub/data/plasticity_pub/processed_data_sImageTimeStack/plasticity_ss96xop-3-C_20181218a_145718.mat` | 45,221,325 | `f8ba7b20a2f70695c1cabe23a2ba46d1e5d582bbd0044992261459d77ed84be1` <!-- pragma: allowlist secret --> |
| `kim2019_scout/extracted/plasticity_pub/data/plasticity_pub/processed_data_sImageTimeStack/plasticity_ss96xop-3-C_20181218b_153727_for_R.mat` | 27,504,439 | `4b87cbc195a14b252b802401046b6a00e0fbd9947080899a540910310a77497f` <!-- pragma: allowlist secret --> |
| `kim2019_scout/extracted/plasticity_pub/data/plasticity_pub/processed_data_sImageTimeStack/plasticity_ss96xop-3-C_20181218b_153727.mat` | 45,416,937 | `302f093550ea50e7b6a9d9514d56c321748d5a95fad6cc1ac6dbadfe863b2354` <!-- pragma: allowlist secret --> |
| `kim2019_scout/extracted/plasticity_pub/data/plasticity_pub/processed_data_sImageTimeStack/plasticity_ss96xop-3-C_20181218c_161716_for_R.mat` | 27,517,778 | `4ba3c4c4a6c2ec8a398fefa2d395aa873779492fc14fb31e89bb422512216f4b` <!-- pragma: allowlist secret --> |
| `kim2019_scout/extracted/plasticity_pub/data/plasticity_pub/processed_data_sImageTimeStack/plasticity_ss96xop-3-C_20181218c_161716.mat` | 45,285,942 | `b869d088050a348f7492c0196db9abdcdbdce80b93b65b7c45a298f681486122` <!-- pragma: allowlist secret --> |
| `kim2019_scout/extracted/plasticity_pub/data/plasticity_pub/processed_data_sImageTimeStack/plasticity_ss96xop-3-C_20181218d_165808_for_R.mat` | 26,139,803 | `dbb12c0e2a69b0b1e81984ab1edcee98e36514a25f15fe1a74be5d57fca07da2` <!-- pragma: allowlist secret --> |
| `kim2019_scout/extracted/plasticity_pub/data/plasticity_pub/processed_data_sImageTimeStack/plasticity_ss96xop-3-C_20181218d_165808.mat` | 45,311,258 | `0a37f4d1175081663e20ddf505db9b67a22055a29582f8ab0a699f1f74b2339c` <!-- pragma: allowlist secret --> |
| `kim2019_scout/extracted/plasticity_pub/data/plasticity_pub/processed_data_sImageTimeStack/plasticity_ss96xop-3-C_20181220a_151043_for_R.mat` | 35,903,038 | `8fd899f295152e7a05febd9aef7b72f3ef81e94c2fc556a76c608b00218c9883` <!-- pragma: allowlist secret --> |
| `kim2019_scout/extracted/plasticity_pub/data/plasticity_pub/processed_data_sImageTimeStack/plasticity_ss96xop-3-C_20181220a_151043.mat` | 57,842,735 | `d2e374c78d15d02d1c592e826d89514bbef9c9b850e347bf6c0b0cd67fcb441d` <!-- pragma: allowlist secret --> |
| `kim2019_scout/extracted/plasticity_pub/data/plasticity_pub/processed_data_sImageTimeStack/plasticity_ss96xop-3-C_20181221a_110908_for_R.mat` | 34,452,627 | `dba63f6dc576ad4b3501c0a4a56a14eb72f2ff18f63594bf52ba4445067bba37` <!-- pragma: allowlist secret --> |
| `kim2019_scout/extracted/plasticity_pub/data/plasticity_pub/processed_data_sImageTimeStack/plasticity_ss96xop-3-C_20181221a_110908.mat` | 57,742,312 | `9d2dfbbc4459cfc01b0e5b6b67da5fd7b1ba2bb3c1322988a1b004282c1f0c0c` <!-- pragma: allowlist secret --> |

## Kim 2019, OFFSET10 with not-reliable scenes (dense forest and bush)

| file | bytes | SHA-256 |
|---|---|---|
| `kim2019_scout/extracted/plasticity_pub/data/plasticity_pub/processed_data_sImageTimeStack/plasticity_ss96xop-3-C_20181129d_122437_for_R.mat` | 36,811,276 | `abb539517ca3e76ce30bb604307eaf08c8ec1bbef445f3678c9d8cb3a77f2b7f` <!-- pragma: allowlist secret --> |
| `kim2019_scout/extracted/plasticity_pub/data/plasticity_pub/processed_data_sImageTimeStack/plasticity_ss96xop-3-C_20181129d_122437.mat` | 59,483,702 | `f105d631fb9f96f6d14f35f51ebd9697af6b7b4744cc3f2e42734541aa63430c` <!-- pragma: allowlist secret --> |
| `kim2019_scout/extracted/plasticity_pub/data/plasticity_pub/processed_data_sImageTimeStack/plasticity_ss96xop-3-C_20181129e_134319_for_R.mat` | 36,598,503 | `a7f405f5c59c22ab5c6a5e4ba7bce9fd5e46ba01979ec1290ed5398b9b2db852` <!-- pragma: allowlist secret --> |
| `kim2019_scout/extracted/plasticity_pub/data/plasticity_pub/processed_data_sImageTimeStack/plasticity_ss96xop-3-C_20181129e_134319.mat` | 59,623,599 | `b4cfd7a52602485185e62f162b40fc542b610d56f2430f5e373e3bfbc2a0409c` <!-- pragma: allowlist secret --> |
| `kim2019_scout/extracted/plasticity_pub/data/plasticity_pub/processed_data_sImageTimeStack/plasticity_ss96xop-3-C_20181129f_144102_for_R.mat` | 36,494,350 | `8c21375d19cdc012399cbc484f74a3e19cb35e27ad26881f2e627c0c8e643305` <!-- pragma: allowlist secret --> |
| `kim2019_scout/extracted/plasticity_pub/data/plasticity_pub/processed_data_sImageTimeStack/plasticity_ss96xop-3-C_20181129f_144102.mat` | 59,869,505 | `a34e90504d0817a9f3734d4938cdff532448b1dcbdbd9edf7877e2ab97cd7f18` <!-- pragma: allowlist secret --> |
| `kim2019_scout/extracted/plasticity_pub/data/plasticity_pub/processed_data_sImageTimeStack/plasticity_ss96xop-3-C_20181129g_152601_for_R.mat` | 35,756,465 | `1fd463bcd464a61bbec0456372e9a6abb5b67ec84816e45635c7592262f88ec7` <!-- pragma: allowlist secret --> |
| `kim2019_scout/extracted/plasticity_pub/data/plasticity_pub/processed_data_sImageTimeStack/plasticity_ss96xop-3-C_20181129g_152601.mat` | 60,347,235 | `5cbda02b41370466d54cae078f02ffd4314fd741ade8837fb00083759bc97338` <!-- pragma: allowlist secret --> |
| `kim2019_scout/extracted/plasticity_pub/data/plasticity_pub/processed_data_sImageTimeStack/plasticity_ss96xop-3-C_20181129h_215439_for_R.mat` | 36,950,712 | `2acec7c86f659d45a9f15a0dda16d1e853d92dd97928853671596670bc9ec9bf` <!-- pragma: allowlist secret --> |
| `kim2019_scout/extracted/plasticity_pub/data/plasticity_pub/processed_data_sImageTimeStack/plasticity_ss96xop-3-C_20181129h_215439.mat` | 59,745,021 | `b14ece0d7faa3986ac2b9f2f259a0fd4074ca21fa2d1897b569555ef529a4aed` <!-- pragma: allowlist secret --> |
| `kim2019_scout/extracted/plasticity_pub/data/plasticity_pub/processed_data_sImageTimeStack/plasticity_ss96xop-3-C_20181129i_223648_for_R.mat` | 32,708,092 | `04bda5f0c60a7e185975502e6a045e4e83212f639f1466c7cfd975f861bf4ee4` <!-- pragma: allowlist secret --> |
| `kim2019_scout/extracted/plasticity_pub/data/plasticity_pub/processed_data_sImageTimeStack/plasticity_ss96xop-3-C_20181129i_223648.mat` | 60,016,597 | `f42d3b5c4591ba8701579be1d2c9c3ac39f182977b346805237536a149eac752` <!-- pragma: allowlist secret --> |
| `kim2019_scout/extracted/plasticity_pub/data/plasticity_pub/processed_data_sImageTimeStack/plasticity_ss96xop-3-C_20181129j_232123_for_R.mat` | 33,620,008 | `94b84e870df88eb1322f993a8b589391e51931dd1dc0a0945656d134b3c74c0d` <!-- pragma: allowlist secret --> |
| `kim2019_scout/extracted/plasticity_pub/data/plasticity_pub/processed_data_sImageTimeStack/plasticity_ss96xop-3-C_20181129j_232123.mat` | 60,366,899 | `2e0454467420b849091b8d24212865be553c0f54f517ccee8d867dcbefa78e96` <!-- pragma: allowlist secret --> |
| `kim2019_scout/extracted/plasticity_pub/data/plasticity_pub/processed_data_sImageTimeStack/plasticity_ss96xop-3-C_20181130a_001237_for_R.mat` | 35,738,174 | `df7aca18eebd990967dddbe6d1c38f82ebdd111643199038f28cd483d08c40b5` <!-- pragma: allowlist secret --> |
| `kim2019_scout/extracted/plasticity_pub/data/plasticity_pub/processed_data_sImageTimeStack/plasticity_ss96xop-3-C_20181130a_001237.mat` | 60,129,234 | `7c6bedca7e2001440c3a7612f181a96c41fd72f81ad54a5813c66d26ec02332b` <!-- pragma: allowlist secret --> |
| `kim2019_scout/extracted/plasticity_pub/data/plasticity_pub/processed_data_sImageTimeStack/plasticity_ss96xop-3-C_20181130b_005834_for_R.mat` | 35,724,651 | `35b56680a6adcd8fa39a07ba837ff2417dec64512cf3ab0e2e0d290bd6a3dcea` <!-- pragma: allowlist secret --> |
| `kim2019_scout/extracted/plasticity_pub/data/plasticity_pub/processed_data_sImageTimeStack/plasticity_ss96xop-3-C_20181130b_005834.mat` | 59,771,850 | `874b71a07356d4c0aee6ad46729d7d59edc34b377b7f56cbe7e3b1fa24ddb1d7` <!-- pragma: allowlist secret --> |
| `kim2019_scout/extracted/plasticity_pub/data/plasticity_pub/processed_data_sImageTimeStack/plasticity_ss96xop-3-C_20181130c_014602_for_R.mat` | 36,296,287 | `2b3ee5f1a3c85b841ec68ad8779fbf277a68ce2650599add33ae50299f93499f` <!-- pragma: allowlist secret --> |
| `kim2019_scout/extracted/plasticity_pub/data/plasticity_pub/processed_data_sImageTimeStack/plasticity_ss96xop-3-C_20181130c_014602.mat` | 59,801,373 | `10614790cfd2a63eb6d03a3c03878b8fad005dafd02f6df125f853882f8c36cf` <!-- pragma: allowlist secret --> |

## Kim 2019, OFFSET10: Janelia natural scenes

| file | bytes | SHA-256 |
|---|---|---|
| `kim2019_scout/extracted/plasticity_pub/data/plasticity_pub/processed_data_sImageTimeStack/plasticity_ss96xop6f_20181106a_142820_for_R.mat` | 34,651,789 | `6b20c724a834fae9f6fbd7be00fd438ae948e0fd5ab50aeb6a64e48b5e9f271f` <!-- pragma: allowlist secret --> |
| `kim2019_scout/extracted/plasticity_pub/data/plasticity_pub/processed_data_sImageTimeStack/plasticity_ss96xop6f_20181106a_142820.mat` | 30,224,103 | `9ac3035aac80d53a70c691cad3bfcb3061362ee2b3fe4f9243418ee9e59276e3` <!-- pragma: allowlist secret --> |
| `kim2019_scout/extracted/plasticity_pub/data/plasticity_pub/processed_data_sImageTimeStack/plasticity_ss96xop6f_20181106b_152216_for_R.mat` | 33,255,428 | `f8fa783776da83d78f460784cbdc7d9134344a87c4df9f07429d798177f67c3f` <!-- pragma: allowlist secret --> |
| `kim2019_scout/extracted/plasticity_pub/data/plasticity_pub/processed_data_sImageTimeStack/plasticity_ss96xop6f_20181106b_152216.mat` | 30,103,688 | `05da6886d79e64b74c043fbaadf4317335897dfd193138130df7c97c1d6297b8` <!-- pragma: allowlist secret --> |
| `kim2019_scout/extracted/plasticity_pub/data/plasticity_pub/processed_data_sImageTimeStack/plasticity_ss96xop6f_20181106c_163156_for_R.mat` | 34,847,947 | `0dbfd0af95a842a8b5ea35702ee076ded81e72fa06d8f07702b99c670b7d0e0a` <!-- pragma: allowlist secret --> |
| `kim2019_scout/extracted/plasticity_pub/data/plasticity_pub/processed_data_sImageTimeStack/plasticity_ss96xop6f_20181106c_163156.mat` | 30,066,431 | `4ae8d6ce8d490d258bab6ab7e2cef3f9724d160fc59280efb7eaba9884dbf4e3` <!-- pragma: allowlist secret --> |
| `kim2019_scout/extracted/plasticity_pub/data/plasticity_pub/processed_data_sImageTimeStack/plasticity_ss96xop6f_20181106d_175659_for_R.mat` | 33,663,543 | `10f38be42f2646b4fba462150382347947839f7326a515d3ed6fbc8809004b63` <!-- pragma: allowlist secret --> |
| `kim2019_scout/extracted/plasticity_pub/data/plasticity_pub/processed_data_sImageTimeStack/plasticity_ss96xop6f_20181106d_175659.mat` | 30,135,811 | `49c545bd58a615a05d9f4f2bf0bbbf579b817324a2611fd912048d058dfc1fa0` <!-- pragma: allowlist secret --> |
| `kim2019_scout/extracted/plasticity_pub/data/plasticity_pub/processed_data_sImageTimeStack/plasticity_ss96xop6f_20181107a_094356_for_R.mat` | 35,333,691 | `a0a959cdec50cff1328bfb58d3b1538637b52c9a5d7f6fce3dfca7176edbd1ba` <!-- pragma: allowlist secret --> |
| `kim2019_scout/extracted/plasticity_pub/data/plasticity_pub/processed_data_sImageTimeStack/plasticity_ss96xop6f_20181107a_094356.mat` | 30,188,981 | `99d187a304f400909635e35ec97cb999b5c1357a04511bed92f9822ee3a826ab` <!-- pragma: allowlist secret --> |
| `kim2019_scout/extracted/plasticity_pub/data/plasticity_pub/processed_data_sImageTimeStack/plasticity_ss96xop6f_20181107b_111910_for_R.mat` | 34,626,843 | `d6a741abeb29590a951026979493122090b5e721a1f5fda3b774516cc35e2959` <!-- pragma: allowlist secret --> |
| `kim2019_scout/extracted/plasticity_pub/data/plasticity_pub/processed_data_sImageTimeStack/plasticity_ss96xop6f_20181107b_111910.mat` | 30,403,597 | `58a64b5b102422a49ad2acbccd010e2a5ecea3f09f7300cbad1a0dd6c0ffa0c2` <!-- pragma: allowlist secret --> |
| `kim2019_scout/extracted/plasticity_pub/data/plasticity_pub/processed_data_sImageTimeStack/plasticity_ss96xop6f_20181107c_124320_for_R.mat` | 36,450,183 | `96d3a99a9dc2ddc9867eac91d499ba63bb6ebbc95356484e1960ee89fea62314` <!-- pragma: allowlist secret --> |
| `kim2019_scout/extracted/plasticity_pub/data/plasticity_pub/processed_data_sImageTimeStack/plasticity_ss96xop6f_20181107c_124320.mat` | 30,158,127 | `4aee7b664a82cec541efa0247d855a1369dabee5cd83aff829b1a47facc7bce6` <!-- pragma: allowlist secret --> |
| `kim2019_scout/extracted/plasticity_pub/data/plasticity_pub/processed_data_sImageTimeStack/plasticity_ss96xop6f_20181107d_134850_for_R.mat` | 35,397,886 | `e4dd81c71353db4f020c7583b9bf0af6cd31eb27dbc81044dadd43f5d0d33899` <!-- pragma: allowlist secret --> |
| `kim2019_scout/extracted/plasticity_pub/data/plasticity_pub/processed_data_sImageTimeStack/plasticity_ss96xop6f_20181107d_134850.mat` | 30,164,992 | `78562879dd45592a960f3019191c2eefd7688a956c7412ffd7a72308353d4bfb` <!-- pragma: allowlist secret --> |
| `kim2019_scout/extracted/plasticity_pub/data/plasticity_pub/processed_data_sImageTimeStack/plasticity_ss96xop6f_20181107e_143404_for_R.mat` | 35,548,643 | `f376ba51d9f93b42b031f6ea865a26c8904523a8b32509a4342ee7bc6c06b98d` <!-- pragma: allowlist secret --> |
| `kim2019_scout/extracted/plasticity_pub/data/plasticity_pub/processed_data_sImageTimeStack/plasticity_ss96xop6f_20181107e_143404.mat` | 30,159,083 | `7ce8eceff34a4570d4ab42c74b7c0d9cd9eb81a0ac7ee2195ead205507f15524` <!-- pragma: allowlist secret --> |
| `kim2019_scout/extracted/plasticity_pub/data/plasticity_pub/processed_data_sImageTimeStack/plasticity_ss96xop6f_20181107f_153052_for_R.mat` | 31,602,796 | `5dba0b3d7caa58d42a1d02b027811a67b31a42e22688240c95aa41d2f2c65b3d` <!-- pragma: allowlist secret --> |
| `kim2019_scout/extracted/plasticity_pub/data/plasticity_pub/processed_data_sImageTimeStack/plasticity_ss96xop6f_20181107f_153052.mat` | 30,052,902 | `c95ecd7fda801f36c2e80a4535c0c1ca2953d6dd1b38d0a672d74085cbb1123b` <!-- pragma: allowlist secret --> |
