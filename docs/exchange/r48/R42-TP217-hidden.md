# R42-TP217-hidden · How often does the first source choice fail after an unannounced reversal?

**1. Question and prediction.** How often does the first source choice fail after an unannounced reversal? Compare hidden and disclosed switches at each history length and refusal rate against a fully informed source choice.

**2. Source and size.** Class P. Generated fixtures only, weekend B registration. 252 cells from seven policies, four histories, three refusal rates and three role conditions. Two calibration sets of 5,000 generated trials. Elapsed 0.031 seconds.

**3. Registered quantities.**

| refusal | pairs | role | policy | net | copy Brier | wrong first | stop | oracle gap |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 0 | 0 | fresh | payoff | 0.7806 | 0.25 | 0.5 | 0 | 0.0077 |
| 0 | 0 | fresh | entropy | 0.7806 | 0.25 | 0.5 | 0 | 0.0077 |
| 0 | 0 | fresh | change | 0.748 | 0.25 | 0.5 | 0 | 0.0403 |
| 0 | 0 | fresh | recent | 0.7806 | 0.25 | 0.5 | 0 | 0.0077 |
| 0 | 0 | fresh | repeat | 0.748 | 0.25 | 0.5 | 0 | 0.0403 |
| 0 | 0 | fresh | archive | 0.7806 | 0.25 | 0.5 | 0 | 0.0077 |
| 0 | 0 | fresh | stop | 0.75 | 0.25 | 1 | 1 | 0.0383 |
| 0 | 0 | hidden flip | payoff | 0.7806 | 0.25 | 0.5 | 0 | 0.0077 |
| 0 | 0 | hidden flip | entropy | 0.7806 | 0.25 | 0.5 | 0 | 0.0077 |
| 0 | 0 | hidden flip | change | 0.748 | 0.25 | 0.5 | 0 | 0.0403 |
| 0 | 0 | hidden flip | recent | 0.7806 | 0.25 | 0.5 | 0 | 0.0077 |
| 0 | 0 | hidden flip | repeat | 0.748 | 0.25 | 0.5 | 0 | 0.0403 |
| 0 | 0 | hidden flip | archive | 0.7806 | 0.25 | 0.5 | 0 | 0.0077 |
| 0 | 0 | hidden flip | stop | 0.75 | 0.25 | 1 | 1 | 0.0383 |
| 0 | 0 | told flip | payoff | 0.7806 | 0.25 | 0.5 | 0 | 0.0077 |
| 0 | 0 | told flip | entropy | 0.7806 | 0.25 | 0.5 | 0 | 0.0077 |
| 0 | 0 | told flip | change | 0.748 | 0.25 | 0.5 | 0 | 0.0403 |
| 0 | 0 | told flip | recent | 0.7806 | 0.25 | 0.5 | 0 | 0.0077 |
| 0 | 0 | told flip | repeat | 0.748 | 0.25 | 0.5 | 0 | 0.0403 |
| 0 | 0 | told flip | archive | 0.7806 | 0.25 | 0.5 | 0 | 0.0077 |
| 0 | 0 | told flip | stop | 0.75 | 0.25 | 1 | 1 | 0.0383 |
| 0 | 1 | fresh | payoff | 0.783064 | 0.2023839 | 0.34 | 0 | 0.005236 |
| 0 | 1 | fresh | entropy | 0.783064 | 0.2023839 | 0.34 | 0 | 0.005236 |
| 0 | 1 | fresh | change | 0.748 | 0.2023839 | 0.5 | 0 | 0.0403 |
| 0 | 1 | fresh | recent | 0.783064 | 0.2023839 | 0.34 | 0 | 0.005236 |
| 0 | 1 | fresh | repeat | 0.748 | 0.2023839 | 0.5 | 0 | 0.0403 |
| 0 | 1 | fresh | archive | 0.7806 | 0.2023839 | 0.5 | 0 | 0.0077 |
| 0 | 1 | fresh | stop | 0.75 | 0.2023839 | 1 | 1 | 0.0383 |
| 0 | 1 | hidden flip | payoff | 0.767704 | 0.3934562 | 0.66 | 0 | 0.020596 |
| 0 | 1 | hidden flip | entropy | 0.767704 | 0.3934562 | 0.66 | 0 | 0.020596 |
| 0 | 1 | hidden flip | change | 0.748 | 0.3934562 | 0.5 | 0 | 0.0403 |
| 0 | 1 | hidden flip | recent | 0.767704 | 0.3934562 | 0.66 | 0 | 0.020596 |
| 0 | 1 | hidden flip | repeat | 0.748 | 0.3934562 | 0.5 | 0 | 0.0403 |
| 0 | 1 | hidden flip | archive | 0.7806 | 0.3934562 | 0.5 | 0 | 0.0077 |
| 0 | 1 | hidden flip | stop | 0.75 | 0.3934562 | 1 | 1 | 0.0383 |
| 0 | 1 | told flip | payoff | 0.7806 | 0.2023839 | 0.5 | 0 | 0.0077 |
| 0 | 1 | told flip | entropy | 0.7806 | 0.2023839 | 0.5 | 0 | 0.0077 |
| 0 | 1 | told flip | change | 0.760896 | 0.2023839 | 0.34 | 0 | 0.027404 |
| 0 | 1 | told flip | recent | 0.772504 | 0.2023839 | 0.66 | 0 | 0.015796 |
| 0 | 1 | told flip | repeat | 0.7528 | 0.2023839 | 0.5 | 0 | 0.0355 |
| 0 | 1 | told flip | archive | 0.7806 | 0.2023839 | 0.5 | 0 | 0.0077 |
| 0 | 1 | told flip | stop | 0.75 | 0.2023839 | 1 | 1 | 0.0383 |
| 0 | 4 | fresh | payoff | 0.7866536 | 0.08808719 | 0.1069069 | 0 | 0.001646366 |
| 0 | 4 | fresh | entropy | 0.7866536 | 0.08808719 | 0.1069069 | 0 | 0.001646366 |
| 0 | 4 | fresh | change | 0.7866536 | 0.08808719 | 0.1069069 | 0 | 0.001646366 |
| 0 | 4 | fresh | recent | 0.783064 | 0.08808719 | 0.34 | 0 | 0.005236 |
| 0 | 4 | fresh | repeat | 0.7559441 | 0.08808719 | 0.5 | 0 | 0.03235585 |
| 0 | 4 | fresh | archive | 0.7806 | 0.08808719 | 0.5 | 0 | 0.0077 |
| 0 | 4 | fresh | stop | 0.75 | 0.08808719 | 1 | 1 | 0.0383 |
| 0 | 4 | hidden flip | payoff | 0.7489167 | 0.7392823 | 0.8930931 | 0 | 0.03938331 |
| 0 | 4 | hidden flip | entropy | 0.7489167 | 0.7392823 | 0.8930931 | 0 | 0.03938331 |
| 0 | 4 | hidden flip | change | 0.7489167 | 0.7392823 | 0.8930931 | 0 | 0.03938331 |
| 0 | 4 | hidden flip | recent | 0.767704 | 0.7392823 | 0.66 | 0 | 0.020596 |
| 0 | 4 | hidden flip | repeat | 0.7182072 | 0.7392823 | 0.5 | 0 | 0.07009279 |
| 0 | 4 | hidden flip | archive | 0.7806 | 0.7392823 | 0.5 | 0 | 0.0077 |
| 0 | 4 | hidden flip | stop | 0.75 | 0.7392823 | 1 | 1 | 0.0383 |
| 0 | 4 | told flip | payoff | 0.7806 | 0.08808719 | 0.5 | 0 | 0.0077 |
| 0 | 4 | told flip | entropy | 0.7806 | 0.08808719 | 0.5 | 0 | 0.0077 |
| 0 | 4 | told flip | change | 0.7796833 | 0.08808719 | 0.1069069 | 0 | 0.008616695 |
| 0 | 4 | told flip | recent | 0.772504 | 0.08808719 | 0.66 | 0 | 0.015796 |
| 0 | 4 | told flip | repeat | 0.7597928 | 0.08808719 | 0.5 | 0 | 0.02850721 |
| 0 | 4 | told flip | archive | 0.7806 | 0.08808719 | 0.5 | 0 | 0.0077 |
| 0 | 4 | told flip | stop | 0.75 | 0.08808719 | 1 | 1 | 0.0383 |
| 0 | 16 | fresh | payoff | 0.7882839 | 0.001042841 | 0.001044991 | 0 | 1.609286e-05 |
| 0 | 16 | fresh | entropy | 0.7882839 | 0.001042841 | 0.001044991 | 0 | 1.609286e-05 |
| 0 | 16 | fresh | change | 0.7882839 | 0.001042841 | 0.001044991 | 0 | 1.609286e-05 |
| 0 | 16 | fresh | recent | 0.783064 | 0.001042841 | 0.34 | 0 | 0.005236 |
| 0 | 16 | fresh | repeat | 0.762931 | 0.001042841 | 0.5 | 0 | 0.02536897 |
| 0 | 16 | fresh | archive | 0.7806 | 0.001042841 | 0.5 | 0 | 0.0077 |
| 0 | 16 | fresh | stop | 0.75 | 0.001042841 | 1 | 1 | 0.0383 |
| 0 | 16 | hidden flip | payoff | 0.7403842 | 0.9971135 | 0.998955 | 0 | 0.04791577 |
| 0 | 16 | hidden flip | entropy | 0.7403842 | 0.9971135 | 0.998955 | 0 | 0.04791577 |
| 0 | 16 | hidden flip | change | 0.7403842 | 0.9971135 | 0.998955 | 0 | 0.04791577 |
| 0 | 16 | hidden flip | recent | 0.767704 | 0.9971135 | 0.66 | 0 | 0.020596 |
| 0 | 16 | hidden flip | repeat | 0.7150313 | 0.9971135 | 0.5 | 0 | 0.07326865 |
| 0 | 16 | hidden flip | archive | 0.7806 | 0.9971135 | 0.5 | 0 | 0.0077 |
| 0 | 16 | hidden flip | stop | 0.75 | 0.9971135 | 1 | 1 | 0.0383 |
| 0 | 16 | told flip | payoff | 0.7882158 | 0.001042841 | 0.001044991 | 0 | 8.422629e-05 |
| 0 | 16 | told flip | entropy | 0.7882158 | 0.001042841 | 0.001044991 | 0 | 8.422629e-05 |
| 0 | 16 | told flip | change | 0.7882158 | 0.001042841 | 0.001044991 | 0 | 8.422629e-05 |
| 0 | 16 | told flip | recent | 0.772504 | 0.001042841 | 0.66 | 0 | 0.015796 |
| 0 | 16 | told flip | repeat | 0.7629687 | 0.001042841 | 0.5 | 0 | 0.02533135 |
| 0 | 16 | told flip | archive | 0.7806 | 0.001042841 | 0.5 | 0 | 0.0077 |
| 0 | 16 | told flip | stop | 0.75 | 0.001042841 | 1 | 1 | 0.0383 |
| 0.25 | 0 | fresh | payoff | 0.76545 | 0.25 | 0.5 | 0 | 0.007025 |
| 0.25 | 0 | fresh | entropy | 0.76545 | 0.25 | 0.5 | 0 | 0.007025 |
| 0.25 | 0 | fresh | change | 0.7435 | 0.25 | 0.5 | 0 | 0.028975 |
| 0.25 | 0 | fresh | recent | 0.76545 | 0.25 | 0.5 | 0 | 0.007025 |
| 0.25 | 0 | fresh | repeat | 0.7435 | 0.25 | 0.5 | 0 | 0.028975 |
| 0.25 | 0 | fresh | archive | 0.76545 | 0.25 | 0.5 | 0 | 0.007025 |
| 0.25 | 0 | fresh | stop | 0.75 | 0.25 | 1 | 1 | 0.022475 |
| 0.25 | 0 | hidden flip | payoff | 0.76545 | 0.25 | 0.5 | 0 | 0.007025 |
| 0.25 | 0 | hidden flip | entropy | 0.76545 | 0.25 | 0.5 | 0 | 0.007025 |
| 0.25 | 0 | hidden flip | change | 0.7435 | 0.25 | 0.5 | 0 | 0.028975 |
| 0.25 | 0 | hidden flip | recent | 0.76545 | 0.25 | 0.5 | 0 | 0.007025 |
| 0.25 | 0 | hidden flip | repeat | 0.7435 | 0.25 | 0.5 | 0 | 0.028975 |
| 0.25 | 0 | hidden flip | archive | 0.76545 | 0.25 | 0.5 | 0 | 0.007025 |
| 0.25 | 0 | hidden flip | stop | 0.75 | 0.25 | 1 | 1 | 0.022475 |
| 0.25 | 0 | told flip | payoff | 0.76545 | 0.25 | 0.5 | 0 | 0.007025 |
| 0.25 | 0 | told flip | entropy | 0.76545 | 0.25 | 0.5 | 0 | 0.007025 |
| 0.25 | 0 | told flip | change | 0.7435 | 0.25 | 0.5 | 0 | 0.028975 |
| 0.25 | 0 | told flip | recent | 0.76545 | 0.25 | 0.5 | 0 | 0.007025 |
| 0.25 | 0 | told flip | repeat | 0.7435 | 0.25 | 0.5 | 0 | 0.028975 |
| 0.25 | 0 | told flip | archive | 0.76545 | 0.25 | 0.5 | 0 | 0.007025 |
| 0.25 | 0 | told flip | stop | 0.75 | 0.25 | 1 | 1 | 0.022475 |
| 0.25 | 1 | fresh | payoff | 0.767136 | 0.2159105 | 0.38 | 0 | 0.005339 |
| 0.25 | 1 | fresh | entropy | 0.767136 | 0.2159105 | 0.38 | 0 | 0.005339 |
| 0.25 | 1 | fresh | change | 0.7435 | 0.2159105 | 0.5 | 0 | 0.028975 |
| 0.25 | 1 | fresh | recent | 0.767136 | 0.2159105 | 0.38 | 0 | 0.005339 |
| 0.25 | 1 | fresh | repeat | 0.7435 | 0.2159105 | 0.5 | 0 | 0.028975 |
| 0.25 | 1 | fresh | archive | 0.76545 | 0.2159105 | 0.5 | 0 | 0.007025 |
| 0.25 | 1 | fresh | stop | 0.75 | 0.2159105 | 1 | 1 | 0.022475 |
| 0.25 | 1 | hidden flip | payoff | 0.758496 | 0.3525794 | 0.62 | 0 | 0.013979 |
| 0.25 | 1 | hidden flip | entropy | 0.758496 | 0.3525794 | 0.62 | 0 | 0.013979 |
| 0.25 | 1 | hidden flip | change | 0.7435 | 0.3525794 | 0.5 | 0 | 0.028975 |
| 0.25 | 1 | hidden flip | recent | 0.758496 | 0.3525794 | 0.62 | 0 | 0.013979 |
| 0.25 | 1 | hidden flip | repeat | 0.7435 | 0.3525794 | 0.5 | 0 | 0.028975 |
| 0.25 | 1 | hidden flip | archive | 0.76545 | 0.3525794 | 0.5 | 0 | 0.007025 |
| 0.25 | 1 | hidden flip | stop | 0.75 | 0.3525794 | 1 | 1 | 0.022475 |
| 0.25 | 1 | told flip | payoff | 0.76545 | 0.2159105 | 0.5 | 0 | 0.007025 |
| 0.25 | 1 | told flip | entropy | 0.76545 | 0.2159105 | 0.5 | 0 | 0.007025 |
| 0.25 | 1 | told flip | change | 0.750454 | 0.2159105 | 0.38 | 0 | 0.022021 |
| 0.25 | 1 | told flip | recent | 0.761196 | 0.2159105 | 0.62 | 0 | 0.011279 |
| 0.25 | 1 | told flip | repeat | 0.7462 | 0.2159105 | 0.5 | 0 | 0.026275 |
| 0.25 | 1 | told flip | archive | 0.76545 | 0.2159105 | 0.5 | 0 | 0.007025 |
| 0.25 | 1 | told flip | stop | 0.75 | 0.2159105 | 1 | 1 | 0.022475 |
| 0.25 | 4 | fresh | payoff | 0.7701313 | 0.1250911 | 0.1668109 | 0 | 0.002343693 |
| 0.25 | 4 | fresh | entropy | 0.7701313 | 0.1250911 | 0.1668109 | 0 | 0.002343693 |
| 0.25 | 4 | fresh | change | 0.7701313 | 0.1250911 | 0.1668109 | 0 | 0.002343693 |
| 0.25 | 4 | fresh | recent | 0.767136 | 0.1250911 | 0.38 | 0 | 0.005339 |
| 0.25 | 4 | fresh | repeat | 0.7464929 | 0.1250911 | 0.5 | 0 | 0.02598214 |
| 0.25 | 4 | fresh | archive | 0.76545 | 0.1250911 | 0.5 | 0 | 0.007025 |
| 0.25 | 4 | fresh | stop | 0.75 | 0.1250911 | 1 | 1 | 0.022475 |
| 0.25 | 4 | hidden flip | payoff | 0.7461417 | 0.6273461 | 0.8331891 | 0 | 0.02633331 |
| 0.25 | 4 | hidden flip | entropy | 0.7461417 | 0.6273461 | 0.8331891 | 0 | 0.02633331 |
| 0.25 | 4 | hidden flip | change | 0.7461417 | 0.6273461 | 0.8331891 | 0 | 0.02633331 |
| 0.25 | 4 | hidden flip | recent | 0.758496 | 0.6273461 | 0.62 | 0 | 0.013979 |
| 0.25 | 4 | hidden flip | repeat | 0.7225032 | 0.6273461 | 0.5 | 0 | 0.04997176 |
| 0.25 | 4 | hidden flip | archive | 0.76545 | 0.6273461 | 0.5 | 0 | 0.007025 |
| 0.25 | 4 | hidden flip | stop | 0.75 | 0.6273461 | 1 | 1 | 0.022475 |
| 0.25 | 4 | told flip | payoff | 0.76545 | 0.1250911 | 0.5 | 0 | 0.007025 |
| 0.25 | 4 | told flip | entropy | 0.76545 | 0.1250911 | 0.5 | 0 | 0.007025 |
| 0.25 | 4 | told flip | change | 0.7628083 | 0.1250911 | 0.1668109 | 0 | 0.00966669 |
| 0.25 | 4 | told flip | recent | 0.761196 | 0.1250911 | 0.62 | 0 | 0.011279 |
| 0.25 | 4 | told flip | repeat | 0.7509968 | 0.1250911 | 0.5 | 0 | 0.02147824 |
| 0.25 | 4 | told flip | archive | 0.76545 | 0.1250911 | 0.5 | 0 | 0.007025 |
| 0.25 | 4 | told flip | stop | 0.75 | 0.1250911 | 1 | 1 | 0.022475 |
| 0.25 | 16 | fresh | payoff | 0.772388 | 0.006118904 | 0.006194232 | 0 | 8.702896e-05 |
| 0.25 | 16 | fresh | entropy | 0.772388 | 0.006118904 | 0.006194232 | 0 | 8.702896e-05 |
| 0.25 | 16 | fresh | change | 0.772388 | 0.006118904 | 0.006194232 | 0 | 8.702896e-05 |
| 0.25 | 16 | fresh | recent | 0.767136 | 0.006118904 | 0.38 | 0 | 0.005339 |
| 0.25 | 16 | fresh | repeat | 0.7544434 | 0.006118904 | 0.5 | 0 | 0.01803161 |
| 0.25 | 16 | fresh | archive | 0.76545 | 0.006118904 | 0.5 | 0 | 0.007025 |
| 0.25 | 16 | fresh | stop | 0.75 | 0.006118904 | 1 | 1 | 0.022475 |
| 0.25 | 16 | hidden flip | payoff | 0.736834 | 0.9825966 | 0.9938058 | 0 | 0.03564104 |
| 0.25 | 16 | hidden flip | entropy | 0.736834 | 0.9825966 | 0.9938058 | 0 | 0.03564104 |
| 0.25 | 16 | hidden flip | change | 0.736834 | 0.9825966 | 0.9938058 | 0 | 0.03564104 |
| 0.25 | 16 | hidden flip | recent | 0.758496 | 0.9825966 | 0.62 | 0 | 0.013979 |
| 0.25 | 16 | hidden flip | repeat | 0.7188894 | 0.9825966 | 0.5 | 0 | 0.05358563 |
| 0.25 | 16 | hidden flip | archive | 0.76545 | 0.9825966 | 0.5 | 0 | 0.007025 |
| 0.25 | 16 | hidden flip | stop | 0.75 | 0.9825966 | 1 | 1 | 0.022475 |
| 0.25 | 16 | told flip | payoff | 0.772116 | 0.006118904 | 0.006194232 | 0 | 0.0003589558 |
| 0.25 | 16 | told flip | entropy | 0.772116 | 0.006118904 | 0.006194232 | 0 | 0.0003589558 |
| 0.25 | 16 | told flip | change | 0.772116 | 0.006118904 | 0.006194232 | 0 | 0.0003589558 |
| 0.25 | 16 | told flip | recent | 0.761196 | 0.006118904 | 0.62 | 0 | 0.011279 |
| 0.25 | 16 | told flip | repeat | 0.7546106 | 0.006118904 | 0.5 | 0 | 0.01786437 |
| 0.25 | 16 | told flip | archive | 0.76545 | 0.006118904 | 0.5 | 0 | 0.007025 |
| 0.25 | 16 | told flip | stop | 0.75 | 0.006118904 | 1 | 1 | 0.022475 |
| 0.6 | 0 | fresh | payoff | 0.75 | 0.25 | 0.5 | 1 | 0.0032 |
| 0.6 | 0 | fresh | entropy | 0.74424 | 0.25 | 1 | 0 | 0.00896 |
| 0.6 | 0 | fresh | change | 0.7372 | 0.25 | 0.5 | 0 | 0.016 |
| 0.6 | 0 | fresh | recent | 0.74424 | 0.25 | 1 | 0 | 0.00896 |
| 0.6 | 0 | fresh | repeat | 0.7372 | 0.25 | 0.5 | 0 | 0.016 |
| 0.6 | 0 | fresh | archive | 0.74424 | 0.25 | 1 | 0 | 0.00896 |
| 0.6 | 0 | fresh | stop | 0.75 | 0.25 | 0.5 | 1 | 0.0032 |
| 0.6 | 0 | hidden flip | payoff | 0.75 | 0.25 | 0.5 | 1 | 0.0032 |
| 0.6 | 0 | hidden flip | entropy | 0.74424 | 0.25 | 1 | 0 | 0.00896 |
| 0.6 | 0 | hidden flip | change | 0.7372 | 0.25 | 0.5 | 0 | 0.016 |
| 0.6 | 0 | hidden flip | recent | 0.74424 | 0.25 | 1 | 0 | 0.00896 |
| 0.6 | 0 | hidden flip | repeat | 0.7372 | 0.25 | 0.5 | 0 | 0.016 |
| 0.6 | 0 | hidden flip | archive | 0.74424 | 0.25 | 1 | 0 | 0.00896 |
| 0.6 | 0 | hidden flip | stop | 0.75 | 0.25 | 0.5 | 1 | 0.0032 |
| 0.6 | 0 | told flip | payoff | 0.75 | 0.25 | 0.5 | 1 | 0.0032 |
| 0.6 | 0 | told flip | entropy | 0.74424 | 0.25 | 1 | 0 | 0.00896 |
| 0.6 | 0 | told flip | change | 0.7372 | 0.25 | 0.5 | 0 | 0.016 |
| 0.6 | 0 | told flip | recent | 0.74424 | 0.25 | 1 | 0 | 0.00896 |
| 0.6 | 0 | told flip | repeat | 0.7372 | 0.25 | 0.5 | 0 | 0.016 |
| 0.6 | 0 | told flip | archive | 0.74424 | 0.25 | 1 | 0 | 0.00896 |
| 0.6 | 0 | told flip | stop | 0.75 | 0.25 | 0.5 | 1 | 0.0032 |
| 0.6 | 1 | fresh | payoff | 0.7504096 | 0.2329063 | 0.436 | 0.936 | 0.0027904 |
| 0.6 | 1 | fresh | entropy | 0.7450182 | 0.2329063 | 0.936 | 0 | 0.00818176 |
| 0.6 | 1 | fresh | change | 0.7372 | 0.2329063 | 0.5 | 0 | 0.016 |
| 0.6 | 1 | fresh | recent | 0.7450182 | 0.2329063 | 0.936 | 0 | 0.00818176 |
| 0.6 | 1 | fresh | repeat | 0.7372 | 0.2329063 | 0.5 | 0 | 0.016 |
| 0.6 | 1 | fresh | archive | 0.74424 | 0.2329063 | 1 | 0 | 0.00896 |
| 0.6 | 1 | fresh | stop | 0.75 | 0.2329063 | 0.5 | 1 | 0.0032 |
| 0.6 | 1 | hidden flip | payoff | 0.747952 | 0.301359 | 0.564 | 0.936 | 0.005248 |
| 0.6 | 1 | hidden flip | entropy | 0.7425606 | 0.301359 | 1 | 0 | 0.01063936 |
| 0.6 | 1 | hidden flip | change | 0.7372 | 0.301359 | 0.5 | 0 | 0.016 |
| 0.6 | 1 | hidden flip | recent | 0.7425606 | 0.301359 | 1 | 0 | 0.01063936 |
| 0.6 | 1 | hidden flip | repeat | 0.7372 | 0.301359 | 0.5 | 0 | 0.016 |
| 0.6 | 1 | hidden flip | archive | 0.74424 | 0.301359 | 1 | 0 | 0.00896 |
| 0.6 | 1 | hidden flip | stop | 0.75 | 0.301359 | 0.5 | 1 | 0.0032 |
| 0.6 | 1 | told flip | payoff | 0.75 | 0.2329063 | 0.5 | 1 | 0.0032 |
| 0.6 | 1 | told flip | entropy | 0.74424 | 0.2329063 | 1 | 0 | 0.00896 |
| 0.6 | 1 | told flip | change | 0.7388794 | 0.2329063 | 0.5 | 0 | 0.01432064 |
| 0.6 | 1 | told flip | recent | 0.7433286 | 0.2329063 | 1 | 0 | 0.00987136 |
| 0.6 | 1 | told flip | repeat | 0.737968 | 0.2329063 | 0.5 | 0 | 0.015232 |
| 0.6 | 1 | told flip | archive | 0.74424 | 0.2329063 | 1 | 0 | 0.00896 |
| 0.6 | 1 | told flip | stop | 0.75 | 0.2329063 | 0.5 | 1 | 0.0032 |
| 0.6 | 4 | fresh | payoff | 0.7513498 | 0.1831841 | 0.2890919 | 0.7890919 | 0.001850188 |
| 0.6 | 4 | fresh | entropy | 0.7468046 | 0.1831841 | 0.7890919 | 0 | 0.006395358 |
| 0.6 | 4 | fresh | change | 0.7372 | 0.1831841 | 0.5 | 0 | 0.016 |
| 0.6 | 4 | fresh | recent | 0.7450182 | 0.1831841 | 0.936 | 0 | 0.00818176 |
| 0.6 | 4 | fresh | repeat | 0.7372 | 0.1831841 | 0.5 | 0 | 0.016 |
| 0.6 | 4 | fresh | archive | 0.74424 | 0.1831841 | 1 | 0 | 0.00896 |
| 0.6 | 4 | fresh | stop | 0.75 | 0.1831841 | 0.5 | 1 | 0.0032 |
| 0.6 | 4 | hidden flip | payoff | 0.7432509 | 0.4514052 | 0.7109081 | 0.7890919 | 0.009949059 |
| 0.6 | 4 | hidden flip | entropy | 0.7387058 | 0.4514052 | 1 | 0 | 0.01449423 |
| 0.6 | 4 | hidden flip | change | 0.7372 | 0.4514052 | 0.5 | 0 | 0.016 |
| 0.6 | 4 | hidden flip | recent | 0.7425606 | 0.4514052 | 1 | 0 | 0.01063936 |
| 0.6 | 4 | hidden flip | repeat | 0.7372 | 0.4514052 | 0.5 | 0 | 0.016 |
| 0.6 | 4 | hidden flip | archive | 0.74424 | 0.4514052 | 1 | 0 | 0.00896 |
| 0.6 | 4 | hidden flip | stop | 0.75 | 0.4514052 | 0.5 | 1 | 0.0032 |
| 0.6 | 4 | told flip | payoff | 0.75 | 0.1831841 | 0.5 | 1 | 0.0032 |
| 0.6 | 4 | told flip | entropy | 0.74424 | 0.1831841 | 1 | 0 | 0.00896 |
| 0.6 | 4 | told flip | change | 0.7427342 | 0.1831841 | 0.5 | 0 | 0.01046577 |
| 0.6 | 4 | told flip | recent | 0.7433286 | 0.1831841 | 1 | 0 | 0.00987136 |
| 0.6 | 4 | told flip | repeat | 0.7397309 | 0.1831841 | 0.5 | 0 | 0.0134691 |
| 0.6 | 4 | told flip | archive | 0.74424 | 0.1831841 | 1 | 0 | 0.00896 |
| 0.6 | 4 | told flip | stop | 0.75 | 0.1831841 | 0.5 | 1 | 0.0032 |
| 0.6 | 16 | fresh | payoff | 0.7528424 | 0.05026683 | 0.05587709 | 0.5558771 | 0.0003576134 |
| 0.6 | 16 | fresh | entropy | 0.7496405 | 0.05026683 | 0.5558771 | 0 | 0.003559465 |
| 0.6 | 16 | fresh | change | 0.7496405 | 0.05026683 | 0.5558771 | 0 | 0.003559465 |
| 0.6 | 16 | fresh | recent | 0.7450182 | 0.05026683 | 0.936 | 0 | 0.00818176 |
| 0.6 | 16 | fresh | repeat | 0.7417248 | 0.05026683 | 0.5 | 0 | 0.01147516 |
| 0.6 | 16 | fresh | archive | 0.74424 | 0.05026683 | 1 | 0 | 0.00896 |
| 0.6 | 16 | fresh | stop | 0.75 | 0.05026683 | 0.5 | 1 | 0.0032 |
| 0.6 | 16 | hidden flip | payoff | 0.7357881 | 0.8522716 | 0.9441229 | 0.5558771 | 0.01741193 |
| 0.6 | 16 | hidden flip | entropy | 0.7325862 | 0.8522716 | 1 | 0 | 0.02061379 |
| 0.6 | 16 | hidden flip | change | 0.7325862 | 0.8522716 | 1 | 0 | 0.02061379 |
| 0.6 | 16 | hidden flip | recent | 0.7425606 | 0.8522716 | 1 | 0 | 0.01063936 |
| 0.6 | 16 | hidden flip | repeat | 0.7246705 | 0.8522716 | 0.5 | 0 | 0.02852947 |
| 0.6 | 16 | hidden flip | archive | 0.74424 | 0.8522716 | 1 | 0 | 0.00896 |
| 0.6 | 16 | hidden flip | stop | 0.75 | 0.8522716 | 0.5 | 1 | 0.0032 |
| 0.6 | 16 | told flip | payoff | 0.7514119 | 0.05026683 | 0.05587709 | 0.4441229 | 0.001788067 |
| 0.6 | 16 | told flip | entropy | 0.74424 | 0.05026683 | 1 | 0 | 0.00896 |
| 0.6 | 16 | told flip | change | 0.7488538 | 0.05026683 | 0.5 | 0 | 0.004346215 |
| 0.6 | 16 | told flip | recent | 0.7433286 | 0.05026683 | 1 | 0 | 0.00987136 |
| 0.6 | 16 | told flip | repeat | 0.7425295 | 0.05026683 | 0.5 | 0 | 0.01067053 |
| 0.6 | 16 | told flip | archive | 0.74424 | 0.05026683 | 1 | 0 | 0.00896 |
| 0.6 | 16 | told flip | stop | 0.75 | 0.05026683 | 0.5 | 1 | 0.0032 |

**4. Verdict.** **Constructed check.** Development accuracies were .7956 and .7754. After 16 pairs without refusals the payoff rule chose the wrong source with probability .00104 in stable conditions, .99896 after an undisclosed flip and .00104 after disclosure. Net payoffs were .78828, .74038 and .78822. Always consulting the archive yielded .78060.

**5. Limit.** Wrong means a different first action from the informed rule. It does not imply a wrong final answer. Only perfect copying or independent noise is possible. Refusal ends the query. The Brier column scores the common belief about copying, including for fixed rules that ignore it. No ledger row. Earlier measurements retain their original status.

**6. Withholding and release.** Individual records, texts, identities and fitted personal weights stay with the source. All available group statistics are reportable under DC.

**7. Tables and code.** [TP217-hidden.json](../../../docs/exchange/r42/dec18b/block-166/results/TP217-hidden.json) · [TOMPATHY_0.3_ENGINE_WEEK_PACKET_2026-12-18_B.md](../../../TOMPATHY_0.3_ENGINE_WEEK_PACKET_2026-12-18_B.md) · [w39_dec18b_stress.py](../../../scripts/w39_dec18b_stress.py) · [spark_cpu-plan.json](../../../docs/exchange/r42/dec18b/block-166/spark_cpu-plan.json) · [SECOND_BLOCK.md](../../../docs/exchange/r42/dec18b/SECOND_BLOCK.md) · [STRESS.md](../../../docs/exchange/r42/dec18b/STRESS.md) · [Report builder](../../../scripts/r48_reports.py)
