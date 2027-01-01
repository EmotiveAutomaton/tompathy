# What separated speech from a smooth cloud?

Only the cavity statistic cleared both references in both banks for the selected fit. Pairs of directions differed more in how often they were active together. Individual directions were less dominant than required, and three-way activation was not as rare as predicted. The joint claim fails even though the likelihood score favors richer models.

Margins subtract the largest of 39 synthetic reference values, separately for a full covariance and a four-factor covariance with residual noise. The main table resamples groups within fitted folds and averages by quarter count. The sensitivity lets all 32 conversation groups vary. Each uses 2,000 draws. The values are on three different scales.

## Held log likelihood per quarter

| Sample | Quarters | Selected | Ten | Thirteen | Thirteen minus ten with 95% interval |
| --- | ---: | ---: | ---: | ---: | ---: |
| VIVAE | 3379 | -1.524438 | -2.493915 | -2.027612 | +0.466303 [+0.372577, +0.527651] |
| SUBESCO | 111542 | -1.740956 | -2.742861 | -2.312569 | +0.430292 [+0.389220, +0.475694] |
| CREMA-D | 71892 | -1.471196 | -2.426629 | -2.010463 | +0.416166 [+0.388363, +0.443508] |
| RAVDESS speech | 20612 | -1.586735 | -2.660738 | -2.179557 | +0.481180 [+0.406897, +0.559730] |
| RAVDESS song | 18336 | -1.576433 | -2.588129 | -2.151448 | +0.436681 [+0.319022, +0.554645] |
| Hilton–Moser | 64464 | -1.438656 | -2.357194 | -1.930983 | +0.426211 [+0.410888, +0.442582] |
| Studio | 271889 | -1.583570 | -2.558484 | -2.128589 | +0.429895 [+0.410083, +0.450150] |
| Seamless | 2070861 | -1.427273 | -2.466677 | -1.883274 | +0.583404 [+0.577916, +0.588778] |

## Influence of the largest group

One component supplies 1,513,080 of the 2,070,861 Seamless quarters. It was absent in 747 of 2,000 all-group draws. Leaving it out of evaluation retained 557,781 quarters. It can still contribute to training in other folds. The thirteen-minus-ten estimate becomes +0.357982. Its all-group interval with all data is +0.583404 [+0.328281, +0.652791].

No point estimate changes sign. For ten directions the exclusion interval now includes zero against both rivals. All six selected-fit margins retain their original direction and interval separation. This diagnostic changes no family position.

## All-group sensitivity

| Panel | Size | Cloud | Statistic | Margin | Lower | Upper | Omit largest |
| --- | --- | --- | --- | ---: | ---: | ---: | ---: |
| Seamless | 18 selected | Full | Concentration | -0.007356 | -0.030109 | -0.003538 | -0.019239 |
| Seamless | 18 selected | Full | Cavity | +0.145500 | +0.028151 | +0.178314 | +0.035845 |
| Seamless | 18 selected | Full | Exclusion | -0.046067 | -0.056129 | -0.043371 | -0.050173 |
| Seamless | 18 selected | Four | Concentration | -0.011897 | -0.031924 | -0.008518 | -0.022330 |
| Seamless | 18 selected | Four | Cavity | +0.164227 | +0.067587 | +0.191334 | +0.073630 |
| Seamless | 18 selected | Four | Exclusion | -0.048145 | -0.056778 | -0.045714 | -0.051761 |
| Seamless | 10 fixed | Full | Concentration | -0.023143 | -0.031582 | -0.019728 | -0.024144 |
| Seamless | 10 fixed | Full | Cavity | +0.116364 | +0.005534 | +0.148046 | +0.013962 |
| Seamless | 10 fixed | Full | Exclusion | +0.003726 | -0.000352 | +0.004671 | +0.001230 |
| Seamless | 10 fixed | Four | Concentration | -0.023594 | -0.033407 | -0.020580 | -0.025671 |
| Seamless | 10 fixed | Four | Cavity | +0.118876 | +0.009311 | +0.149816 | +0.020695 |
| Seamless | 10 fixed | Four | Exclusion | +0.003721 | -0.000683 | +0.004759 | +0.000851 |
| Seamless | 13 fixed | Full | Concentration | -0.018041 | -0.031467 | -0.016195 | -0.023379 |
| Seamless | 13 fixed | Full | Cavity | +0.135005 | +0.008657 | +0.169608 | +0.019007 |
| Seamless | 13 fixed | Full | Exclusion | -0.039772 | -0.050197 | -0.036794 | -0.046819 |
| Seamless | 13 fixed | Four | Concentration | -0.019191 | -0.035226 | -0.016787 | -0.026555 |
| Seamless | 13 fixed | Four | Cavity | +0.151112 | +0.027724 | +0.184795 | +0.037619 |
| Seamless | 13 fixed | Four | Exclusion | -0.040441 | -0.051813 | -0.037109 | -0.048758 |

## By panel with the registered resampling

| Panel | Size | Cloud | Statistic | Margin | Lower | Upper |
| --- | --- | --- | --- | ---: | ---: | ---: |
| VIVAE | 18 selected | Full | Concentration | -0.037117 | -0.049105 | -0.032246 |
| VIVAE | 18 selected | Full | Cavity | -0.057436 | -0.104462 | -0.057364 |
| VIVAE | 18 selected | Full | Exclusion | -0.045340 | -0.056579 | -0.042432 |
| VIVAE | 18 selected | Four | Concentration | -0.042642 | -0.053256 | -0.037281 |
| VIVAE | 18 selected | Four | Cavity | -0.055934 | -0.089991 | -0.049816 |
| VIVAE | 18 selected | Four | Exclusion | -0.044128 | -0.058751 | -0.041372 |
| VIVAE | 10 fixed | Full | Concentration | -0.035641 | -0.049065 | -0.029214 |
| VIVAE | 10 fixed | Full | Cavity | -0.080777 | -0.142251 | -0.072139 |
| VIVAE | 10 fixed | Full | Exclusion | -0.018877 | -0.031451 | -0.015480 |
| VIVAE | 10 fixed | Four | Concentration | -0.037323 | -0.049367 | -0.031155 |
| VIVAE | 10 fixed | Four | Cavity | -0.089700 | -0.143817 | -0.073394 |
| VIVAE | 10 fixed | Four | Exclusion | -0.019644 | -0.032994 | -0.017239 |
| VIVAE | 13 fixed | Full | Concentration | -0.040953 | -0.052604 | -0.034387 |
| VIVAE | 13 fixed | Full | Cavity | -0.071873 | -0.111441 | -0.068566 |
| VIVAE | 13 fixed | Full | Exclusion | -0.039609 | -0.056769 | -0.034427 |
| VIVAE | 13 fixed | Four | Concentration | -0.040497 | -0.052507 | -0.034971 |
| VIVAE | 13 fixed | Four | Cavity | -0.062947 | -0.105946 | -0.049438 |
| VIVAE | 13 fixed | Four | Exclusion | -0.040437 | -0.056641 | -0.036039 |
| SUBESCO | 18 selected | Full | Concentration | -0.017832 | -0.028728 | -0.008224 |
| SUBESCO | 18 selected | Full | Cavity | +0.062657 | +0.052827 | +0.110708 |
| SUBESCO | 18 selected | Full | Exclusion | -0.048308 | -0.056258 | -0.041924 |
| SUBESCO | 18 selected | Four | Concentration | -0.021611 | -0.032440 | -0.011855 |
| SUBESCO | 18 selected | Four | Cavity | +0.094042 | +0.081735 | +0.139198 |
| SUBESCO | 18 selected | Four | Exclusion | -0.050148 | -0.058543 | -0.043812 |
| SUBESCO | 10 fixed | Full | Concentration | -0.024945 | -0.035464 | -0.015685 |
| SUBESCO | 10 fixed | Full | Cavity | +0.039344 | +0.030290 | +0.073524 |
| SUBESCO | 10 fixed | Full | Exclusion | -0.003358 | -0.007204 | -0.002986 |
| SUBESCO | 10 fixed | Four | Concentration | -0.027306 | -0.038134 | -0.017791 |
| SUBESCO | 10 fixed | Four | Cavity | +0.049061 | +0.040431 | +0.084637 |
| SUBESCO | 10 fixed | Four | Exclusion | -0.005093 | -0.008909 | -0.004265 |
| SUBESCO | 13 fixed | Full | Concentration | -0.020251 | -0.031561 | -0.010277 |
| SUBESCO | 13 fixed | Full | Cavity | +0.048489 | +0.036518 | +0.094766 |
| SUBESCO | 13 fixed | Full | Exclusion | -0.046147 | -0.053854 | -0.041382 |
| SUBESCO | 13 fixed | Four | Concentration | -0.023948 | -0.035361 | -0.013764 |
| SUBESCO | 13 fixed | Four | Cavity | +0.049002 | +0.037793 | +0.094428 |
| SUBESCO | 13 fixed | Four | Exclusion | -0.048991 | -0.056928 | -0.044705 |
| CREMA-D | 18 selected | Full | Concentration | +0.003277 | -0.001711 | +0.004806 |
| CREMA-D | 18 selected | Full | Cavity | +0.075701 | +0.062634 | +0.080105 |
| CREMA-D | 18 selected | Full | Exclusion | -0.016365 | -0.020525 | -0.015891 |
| CREMA-D | 18 selected | Four | Concentration | +0.000741 | -0.003935 | +0.002654 |
| CREMA-D | 18 selected | Four | Cavity | +0.088712 | +0.074711 | +0.093308 |
| CREMA-D | 18 selected | Four | Exclusion | -0.017784 | -0.021965 | -0.017425 |
| CREMA-D | 10 fixed | Full | Concentration | -0.001641 | -0.005751 | -0.000420 |
| CREMA-D | 10 fixed | Full | Cavity | +0.050546 | +0.033124 | +0.051670 |
| CREMA-D | 10 fixed | Full | Exclusion | -0.001464 | -0.007429 | -0.001987 |
| CREMA-D | 10 fixed | Four | Concentration | -0.002721 | -0.006461 | -0.001169 |
| CREMA-D | 10 fixed | Four | Cavity | +0.057491 | +0.038125 | +0.057313 |
| CREMA-D | 10 fixed | Four | Exclusion | -0.002239 | -0.007662 | -0.002417 |
| CREMA-D | 13 fixed | Full | Concentration | +0.000815 | -0.003728 | +0.002652 |
| CREMA-D | 13 fixed | Full | Cavity | +0.059393 | +0.043042 | +0.062853 |
| CREMA-D | 13 fixed | Full | Exclusion | -0.014302 | -0.018519 | -0.014115 |
| CREMA-D | 13 fixed | Four | Concentration | -0.000344 | -0.004949 | +0.001359 |
| CREMA-D | 13 fixed | Four | Cavity | +0.068972 | +0.051527 | +0.072865 |
| CREMA-D | 13 fixed | Four | Exclusion | -0.014392 | -0.019290 | -0.014847 |
| RAVDESS speech | 18 selected | Full | Concentration | -0.006646 | -0.017434 | +0.000387 |
| RAVDESS speech | 18 selected | Full | Cavity | +0.046988 | +0.034038 | +0.077449 |
| RAVDESS speech | 18 selected | Full | Exclusion | -0.041054 | -0.049425 | -0.035833 |
| RAVDESS speech | 18 selected | Four | Concentration | -0.011104 | -0.021189 | -0.003799 |
| RAVDESS speech | 18 selected | Four | Cavity | +0.078365 | +0.057476 | +0.103168 |
| RAVDESS speech | 18 selected | Four | Exclusion | -0.041926 | -0.050756 | -0.037114 |
| RAVDESS speech | 10 fixed | Full | Concentration | -0.019072 | -0.027908 | -0.014275 |
| RAVDESS speech | 10 fixed | Full | Cavity | +0.000726 | -0.026001 | +0.019964 |
| RAVDESS speech | 10 fixed | Full | Exclusion | -0.004389 | -0.013875 | -0.003880 |
| RAVDESS speech | 10 fixed | Four | Concentration | -0.019880 | -0.028516 | -0.014862 |
| RAVDESS speech | 10 fixed | Four | Cavity | +0.014002 | -0.013890 | +0.029201 |
| RAVDESS speech | 10 fixed | Four | Exclusion | -0.003377 | -0.013418 | -0.002808 |
| RAVDESS speech | 13 fixed | Full | Concentration | -0.014855 | -0.024894 | -0.008570 |
| RAVDESS speech | 13 fixed | Full | Cavity | +0.031003 | +0.007951 | +0.049737 |
| RAVDESS speech | 13 fixed | Full | Exclusion | -0.033100 | -0.042506 | -0.031060 |
| RAVDESS speech | 13 fixed | Four | Concentration | -0.016092 | -0.026349 | -0.010414 |
| RAVDESS speech | 13 fixed | Four | Cavity | +0.039019 | +0.015708 | +0.057680 |
| RAVDESS speech | 13 fixed | Four | Exclusion | -0.034057 | -0.043646 | -0.033460 |
| RAVDESS song | 18 selected | Full | Concentration | +0.000837 | -0.009821 | +0.006311 |
| RAVDESS song | 18 selected | Full | Cavity | +0.065367 | +0.047835 | +0.110868 |
| RAVDESS song | 18 selected | Full | Exclusion | -0.029013 | -0.038577 | -0.025260 |
| RAVDESS song | 18 selected | Four | Concentration | -0.003443 | -0.013818 | +0.001899 |
| RAVDESS song | 18 selected | Four | Cavity | +0.082935 | +0.067745 | +0.127126 |
| RAVDESS song | 18 selected | Four | Exclusion | -0.031073 | -0.040851 | -0.026980 |
| RAVDESS song | 10 fixed | Full | Concentration | -0.010135 | -0.019626 | -0.004480 |
| RAVDESS song | 10 fixed | Full | Cavity | +0.042450 | +0.010552 | +0.070701 |
| RAVDESS song | 10 fixed | Full | Exclusion | -0.006913 | -0.016763 | -0.005777 |
| RAVDESS song | 10 fixed | Four | Concentration | -0.011692 | -0.021492 | -0.006068 |
| RAVDESS song | 10 fixed | Four | Cavity | +0.039241 | +0.012135 | +0.068197 |
| RAVDESS song | 10 fixed | Four | Exclusion | -0.008157 | -0.019679 | -0.006574 |
| RAVDESS song | 13 fixed | Full | Concentration | -0.007810 | -0.019402 | -0.001521 |
| RAVDESS song | 13 fixed | Full | Cavity | +0.039606 | +0.017457 | +0.076354 |
| RAVDESS song | 13 fixed | Full | Exclusion | -0.027657 | -0.037413 | -0.026343 |
| RAVDESS song | 13 fixed | Four | Concentration | -0.009243 | -0.021019 | -0.003250 |
| RAVDESS song | 13 fixed | Four | Cavity | +0.050829 | +0.029916 | +0.091710 |
| RAVDESS song | 13 fixed | Four | Exclusion | -0.026784 | -0.036162 | -0.025165 |
| Hilton–Moser | 18 selected | Full | Concentration | -0.007104 | -0.010061 | -0.006184 |
| Hilton–Moser | 18 selected | Full | Cavity | +0.013821 | +0.004478 | +0.015190 |
| Hilton–Moser | 18 selected | Full | Exclusion | -0.016470 | -0.019795 | -0.016342 |
| Hilton–Moser | 18 selected | Four | Concentration | -0.008073 | -0.010952 | -0.007152 |
| Hilton–Moser | 18 selected | Four | Cavity | +0.031027 | +0.019262 | +0.031187 |
| Hilton–Moser | 18 selected | Four | Exclusion | -0.016676 | -0.020128 | -0.016556 |
| Hilton–Moser | 10 fixed | Full | Concentration | -0.006575 | -0.009465 | -0.005645 |
| Hilton–Moser | 10 fixed | Full | Cavity | +0.012286 | -0.002048 | +0.012580 |
| Hilton–Moser | 10 fixed | Full | Exclusion | +0.000027 | -0.004572 | +0.000823 |
| Hilton–Moser | 10 fixed | Four | Concentration | -0.007084 | -0.009906 | -0.005957 |
| Hilton–Moser | 10 fixed | Four | Cavity | +0.016684 | +0.002073 | +0.016597 |
| Hilton–Moser | 10 fixed | Four | Exclusion | +0.000601 | -0.004247 | +0.000768 |
| Hilton–Moser | 13 fixed | Full | Concentration | -0.006637 | -0.009566 | -0.005529 |
| Hilton–Moser | 13 fixed | Full | Cavity | +0.013222 | +0.002002 | +0.015460 |
| Hilton–Moser | 13 fixed | Full | Exclusion | -0.007918 | -0.011580 | -0.007219 |
| Hilton–Moser | 13 fixed | Four | Concentration | -0.006926 | -0.010109 | -0.006099 |
| Hilton–Moser | 13 fixed | Four | Cavity | +0.028627 | +0.014481 | +0.028516 |
| Hilton–Moser | 13 fixed | Four | Exclusion | -0.007885 | -0.011821 | -0.007544 |
| Studio | 18 selected | Full | Concentration | -0.009099 | -0.014423 | -0.006010 |
| Studio | 18 selected | Full | Cavity | +0.051847 | +0.045408 | +0.069868 |
| Studio | 18 selected | Full | Exclusion | -0.031726 | -0.036160 | -0.030064 |
| Studio | 18 selected | Four | Concentration | -0.011956 | -0.017075 | -0.008776 |
| Studio | 18 selected | Four | Cavity | +0.074640 | +0.066443 | +0.090805 |
| Studio | 18 selected | Four | Exclusion | -0.032956 | -0.037476 | -0.031391 |
| Studio | 10 fixed | Full | Concentration | -0.014115 | -0.019179 | -0.011010 |
| Studio | 10 fixed | Full | Cavity | +0.031470 | +0.022855 | +0.041801 |
| Studio | 10 fixed | Full | Exclusion | -0.002326 | -0.006072 | -0.003315 |
| Studio | 10 fixed | Four | Concentration | -0.015572 | -0.020599 | -0.012348 |
| Studio | 10 fixed | Four | Cavity | +0.039231 | +0.030071 | +0.049592 |
| Studio | 10 fixed | Four | Exclusion | -0.003039 | -0.006709 | -0.003859 |
| Studio | 13 fixed | Full | Concentration | -0.011301 | -0.016689 | -0.007855 |
| Studio | 13 fixed | Full | Cavity | +0.040189 | +0.031350 | +0.056079 |
| Studio | 13 fixed | Full | Exclusion | -0.027592 | -0.031962 | -0.026684 |
| Studio | 13 fixed | Four | Concentration | -0.013281 | -0.018830 | -0.009850 |
| Studio | 13 fixed | Four | Cavity | +0.047303 | +0.037864 | +0.061882 |
| Studio | 13 fixed | Four | Exclusion | -0.028858 | -0.033686 | -0.028417 |
| Seamless | 18 selected | Full | Concentration | -0.007356 | -0.008196 | -0.006606 |
| Seamless | 18 selected | Full | Cavity | +0.145500 | +0.142911 | +0.149699 |
| Seamless | 18 selected | Full | Exclusion | -0.046067 | -0.046646 | -0.045511 |
| Seamless | 18 selected | Four | Concentration | -0.011897 | -0.012709 | -0.011193 |
| Seamless | 18 selected | Four | Cavity | +0.164227 | +0.162038 | +0.168071 |
| Seamless | 18 selected | Four | Exclusion | -0.048145 | -0.048701 | -0.047613 |
| Seamless | 10 fixed | Full | Concentration | -0.023143 | -0.023812 | -0.022516 |
| Seamless | 10 fixed | Full | Cavity | +0.116364 | +0.113772 | +0.119217 |
| Seamless | 10 fixed | Full | Exclusion | +0.003726 | +0.003319 | +0.003969 |
| Seamless | 10 fixed | Four | Concentration | -0.023594 | -0.024271 | -0.022996 |
| Seamless | 10 fixed | Four | Cavity | +0.118876 | +0.116522 | +0.121601 |
| Seamless | 10 fixed | Four | Exclusion | +0.003721 | +0.003360 | +0.003928 |
| Seamless | 13 fixed | Full | Concentration | -0.018041 | -0.018878 | -0.017294 |
| Seamless | 13 fixed | Full | Cavity | +0.135005 | +0.132264 | +0.138566 |
| Seamless | 13 fixed | Full | Exclusion | -0.039772 | -0.040595 | -0.038955 |
| Seamless | 13 fixed | Four | Concentration | -0.019191 | -0.020003 | -0.018459 |
| Seamless | 13 fixed | Four | Cavity | +0.151112 | +0.148114 | +0.154759 |
| Seamless | 13 fixed | Four | Exclusion | -0.040441 | -0.041212 | -0.039617 |

The TESS word transfer is external. Song stays separate. No emotion label is assigned to a fitted direction. [Original methods](SPEECH_SELECTION.md) · [Sensitivity plan](SPEECH_CLUSTER_CHECK.md) · [Aggregate source record](results/TP292-test.json)
