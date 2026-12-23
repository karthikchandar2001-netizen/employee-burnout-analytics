# Data Dictionary — Employee Burnout and Psychosocial Health Survey

## Dataset Source, Attribution & Licence

- **Dataset Title:** *Dataset. Psychosocial and Occupational Predictors of Health Among Spanish University Employees: The Role of Job Type, Contract Status, and Seniority*
- **Authors:** Ángela Asensio-Martínez, Alejandra Aguilar-Latorre, Barbara Masluk, Sandra León-Herrera, Raquel Sánchez Recio, and Bárbara Oliván-Blázquez (2025)
- **Institution:** University of Zaragoza & Institute for Health Research Aragón (IIS Aragón), Spain
- **Repository & DOI:** Zenodo — [https://doi.org/10.5281/zenodo.17662702](https://doi.org/10.5281/zenodo.17662702)
- **Original File Name:** `dataset_health_employees.csv` (saved locally as `data/survey.csv`)
- **Licence:** **Creative Commons Attribution 4.0 International (CC BY 4.0)** — free to share and adapt with proper attribution.
- **Note:** This is a **public open-licence survey dataset of Spanish university employees**. It is **not** a survey of IT professionals and **not** the project author's own survey.
- **Privacy Check:** All responses are anonymised numeric IDs and coded questionnaire scores. There are no names, emails, phone numbers, or free-text personal details in the file.

---

## File Summary

- **Rows:** 458 respondents (1 row per employee)
- **Columns:** 212 columns (individual survey item scores + pre-computed scale totals and recoded groups)
- **Delimiter:** Semicolon (`;`)
- **Decimal Format:** European decimal comma (`,`), e.g., `2,75` means `2.75` (1,715 cells contain decimal commas)
- **Duplicates:** 0 exact duplicate rows, 0 duplicate `ID` values
- **Columns NOT in this file:** There is **no** `remote` / `hybrid` / `onsite` work-mode column and **no** dedicated `work_life_balance` score. Group comparisons in this project use the real columns available in the file (job type, contract status, seniority, age group, and sex).

---

## Plain-English Guide to Columns

> Individual questionnaire items (such as `Tecno_1`–`Tecno_16`, `GHQ_1`–`GHQ_12`, `PSS_1`–`PSS_10`, `MBI_GS_1`–`MBI_GS_15`, `AP_1a`–`AP_2d`, `SL_1`–`SL_15`, `CDRISC_1`–`CDRISC_10`, `AWLS_1`–`AWLS_18`, `TIC_1`–`TIC_35`) are the raw single-question ratings used to calculate the summary scores below. Reverse-scored helper items end in `R` (e.g., `PSS_4R`, `AWLS_1R`).

### 1. Participant & Job Details (17 columns)

| Column | Plain-English Meaning | Type / Values | Missing |
|---|---|---|---|
| `ID` | Anonymised participant number | Integer (unique, 458 values) | 0 |
| `Sexo` | Sex (`1` = Female [240], `2` = Male [218]) | Coded category | 0 |
| `Edad` | Age in years | Integer (23–70, mean 49.6) | 0 |
| `Edad_rec` | Age group (`1` = 23–43 yrs [106], `2` = 44–70 yrs [352]) | Coded category | 0 |
| `Residencia` | Place/living-area code | Coded category (values 1, 2, 4, 5, 6) | 0 |
| `Estado_Civil` | Marital status code | Coded category (1–4) | 0 |
| `Estciv_rec` | Recoded marital status (2 groups) | Coded category (1–2) | 0 |
| `Convivencia` | Household/living arrangement code | Coded category (values 1, 2, 3, 4, 6) | 0 |
| `Convivencia_rec` | Recoded living arrangement (2 groups) | Coded category (1–2) | 0 |
| `Personas_a_cargo` | Number of dependents / people in care | Integer (0–4) | 0 |
| `Antigüedad` | Seniority / tenure bracket (1–5; higher = longer tenure). Raw codes: `1` (n=25, med. age 38), `2` (n=48, med. age 36), `3` (n=55, med. age 44), `4` (n=54, med. age 45.5), `5` (n=276, med. age 54). Exact year boundaries for codes `1–4` are **unverified** (assumed increasing brackets below 12 years). | Ordinal code (1–5) | 0 |
| `Antigüedad_rec` | Recoded seniority: `1` = Under 12 years [182, 39.7%], `2` = 12+ years [276, 60.3%] — verified against the published paper's 60.3% statistic. | Coded category | 0 |
| `Contrato` | Detailed contract type code | Coded category (1–4) | 0 |
| `Contrato_rec` | Recoded contract (`1` = Permanent [271], `2` = Temporary/Non-permanent [187]) | Coded category | 0 |
| `Puesto` | Job type (`1` = Academic & Research Staff [258], `2` = Administrative & Service Staff [200]) | Coded category | 0 |
| `Intencion_abandono` | Turnover intention (raw item, 1–5; codes `1`–`2` grouped together in `Intencion_abandono_rec`) | Ordinal code (1–5) | 0 |
| `Intencion_abandono_rec` | Recoded turnover intention (`1` = codes 1–2 [73], `2` = codes 3–5 [385]) | Coded category | 0 |

### 2. Technostress (30 columns: `Tecno_1`–`Tecno_16` + 14 summary columns)

| Column | Plain-English Meaning | Type / Values | Missing |
|---|---|---|---|
| `Tecno_1`–`Tecno_16` | Individual technostress questionnaire items | Numeric item scores | 0 |
| `Tecno_fatiga` | Techno-fatigue subscale score (mean/grouped) | Numeric (0–2) | 0 |
| `Tecno_ansiedad` | Techno-anxiety subscale mean | Float (0.00–6.00) | 0 |
| `Tecno_escepticismo` | Techno-skepticism subscale mean | Float (0.00–6.00) | 0 |
| `Tecno_ineficacia` | Techno-inefficacy subscale mean | Float (0.00–5.75) | 0 |
| `Tecno_fatiga_recod`, `Tecno_ansiedad_recod`, `Tecno_escepticismo_recod`, `Tecno_ineficacia_recod` | Binary flags (`0`/`1`) for each technostress subscale | Binary (0/1) | 0 |
| `Tecnofatiga`, `Tecnoansiedad` | Combined severity level for techno-fatigue / techno-anxiety | Ordinal (0–3) | 0 |
| `Tecnoestrés` | Overall technostress severity score (higher = more technostress) | Integer (0–6, mean 3.14) | 0 |
| `Tecnofatiga_dicot`, `Tecnoansiedad_dicot`, `Tecnoestrés_dicot` | Binary risk flags (`1` = high score; e.g., `Tecnoestrés_dicot = 1` when `Tecnoestrés = 6` [140 people]) | Binary (0/1) | 0 |

### 3. General Health / Psychological Distress — GHQ-12 (14 columns)

| Column | Plain-English Meaning | Type / Values | Missing |
|---|---|---|---|
| `GHQ_1`–`GHQ_12` | 12 General Health Questionnaire items | Numeric item scores | 0 |
| `GHQ_Total` | Total distress score (higher = worse psychological health) | Integer (1–36, mean 12.98) | 0 |
| `GHQ_dicot` | Distress risk flag (`0` = score 1–12 [277], `1` = score 13–36 [181]) | Binary (0/1) | 0 |

### 4. Perceived Stress — PSS-10 (15 columns)

| Column | Plain-English Meaning | Type / Values | Missing |
|---|---|---|---|
| `PSS_1`–`PSS_10` (+ `PSS_4R`, `PSS_5R`, `PSS_7R`, `PSS_8R`) | 10 Perceived Stress Scale items and 4 reverse-scored items | Numeric item scores | 0 |
| `PSS_Total` | Total perceived stress score (higher = more stress) | Integer (0–39, mean 17.66) | 0 |

### 5. Burnout — MBI-GS (25 columns)

| Column | Plain-English Meaning | Type / Values | Missing |
|---|---|---|---|
| `MBI_GS_1`–`MBI_GS_15` | 15 Maslach Burnout Inventory — General Survey items | Numeric item scores | 0 |
| `MBI_GS_Agotamiento` | Emotional exhaustion subscale (higher = more exhausted) | Float (0.00–6.00, mean 2.50) | 0 |
| `MBI_GS_Cinismo` | Cynicism / detachment subscale (higher = more cynical) | Float (0.00–6.00, mean 2.10) | 0 |
| `MBI_GS_Eficacia` | Professional efficacy subscale (higher = feeling more effective) | Float (0.67–6.00, mean 4.77) | 0 |
| `MBI_GS_Agotamiento_recod`, `MBI_GS_Cinismo_recod`, `MBI_GS_Eficacia_recod` | Binary flags (`0`/`1`) for each burnout dimension | Binary (0/1) | 0 |
| `Cinismo_Agotamiento` | Combined count of high cynicism + high exhaustion flags | Ordinal (0–2) | 0 |
| `CI_AG`, `EF` | Sparse helper flags used to compute total burnout (`CI_AG` only stores `2` when present; `EF` only stores `1` when present) | Sparse flag | **268** (`CI_AG`), **284** (`EF`) |
| `MBI_GS_Total_corregida` | Overall burnout indicator (`1` = meets burnout criteria [115], `0` = does not [343]) | Binary (0/1) | 0 |

### 6. Social Support — AP (15 columns)

| Column | Plain-English Meaning | Type / Values | Missing |
|---|---|---|---|
| `AP_1a`–`AP_2d` | Individual social support items | Numeric item scores | 0 |
| `AP_emocional_laboral_2` | Emotional support at work (higher = more support) | Integer (0–15, mean 10.52) | 0 |
| `AP_emocional_NO_laboral_2` | Emotional support outside work (higher = more support) | Integer (0–12, mean 8.44) | 0 |
| `AP_instrumental_laboral_2` | Practical/instrumental support at work (higher = more support) | Integer (0–9, mean 6.12) | 0 |

### 7. Job Satisfaction — SL (18 columns)

| Column | Plain-English Meaning | Type / Values | Missing |
|---|---|---|---|
| `SL_1`–`SL_15` | Individual job satisfaction items | Numeric item scores | 0 |
| `SL_extrinseca` | Extrinsic job satisfaction (pay, conditions, security) | Integer (mean not shown separately) | 0 |
| `SL_intrinseca` | Intrinsic job satisfaction (meaning, autonomy, growth) | Integer | 0 |
| `SL_total` | Total job satisfaction score (higher = more satisfied) | Integer (20–105, mean 70.41) | 0 |

### 8. Resilience — CD-RISC-10 (11 columns)

| Column | Plain-English Meaning | Type / Values | Missing |
|---|---|---|---|
| `CDRISC_1`–`CDRISC_10` | 10 Connor-Davidson Resilience Scale items | Numeric item scores | 0 |
| `CDRISC_total` | Total resilience score (higher = more resilient) | Integer (2–40, mean 28.35) | 0 |

### 9. Areas of Worklife — AWLS (29 columns)

| Column | Plain-English Meaning | Type / Values | Missing |
|---|---|---|---|
| `AWLS_1`–`AWLS_18` (+ `1R`, `2R`, `3R`, `9R`, `12R`) | 18 Areas of Worklife items and 5 reverse-scored items | Numeric item scores | 0 |
| `AWLS_sobrecarga` | Workload *fit* (higher = more manageable workload, NOT heavier overload; correlates negatively with exhaustion, *r* ≈ −0.56) | Integer (3–15, mean 8.60) | 0 |
| `AWLS_control` | Control / autonomy at work (higher = better fit) | Integer (3–15, mean 9.81) | 0 |
| `AWLS_comunidad` | Workplace community / team relations (higher = better fit) | Integer (3–15, mean 11.10) | 0 |
| `AWLS_justicia` | Perceived fairness at work (higher = better fit) | Integer (3–15, mean 8.31) | 0 |
| `AWLS_valores` | Alignment with workplace values (higher = better fit) | Integer (3–15, mean 8.97) | 0 |
| `AWLS_recompensas` | Rewards / recognition (higher = better fit) | Integer (3–15, mean 10.21) | 0 |

### 10. ICT / Digital Competence — TIC (38 columns)

| Column | Plain-English Meaning | Type / Values | Missing |
|---|---|---|---|
| `TIC_1`–`TIC_8` | ICT knowledge items | Numeric item scores | 0 |
| `TIC_conocimiento` | ICT knowledge score (answered by all staff) | Integer (1–24, mean 14.91) | 0 |
| `TIC_9`–`TIC_19`, `TIC_Uso` | ICT usage items and total score | Integer (0–33, mean 17.11) | **204** (199 of 200 Admin staff + 5 Academic) |
| `TIC_20`–`TIC_35`, `TIC_Aptitudinal` | ICT attitude/aptitude items and total score | Integer (0–48, mean 28.27) | **204** (199 of 200 Admin staff + 5 Academic) |

---

## Coding Notes & Limitations

- The Zenodo record does **not** include a separate codebook PDF.
- **Verified against the published PLOS ONE paper** (Asensio-Martínez et al., 2026, via exact group counts/percentages):
  - `Sexo` (`sex`): `1` = Female (240, 52.4%), `2` = Male (218, 47.6%)
  - `Puesto` (`job_type`): `1` = Academic & Research Staff (258, 56.3%), `2` = Administrative & Service Staff (200, 43.7%)
  - `Contrato_rec` (`contract_status`): `1` = Permanent (271, 59.2%), `2` = Temporary / Other (187, 40.8%)
  - `Antigüedad_rec` (`seniority_group`): `1` = Under 12 years (182, 39.7%), `2` = 12+ years (276, 60.3% — matches the paper's 60.3% figure)
- **Assumed / NOT verified against an official codebook:**
  - Individual raw `Antigüedad` sub-codes `1–4` (below 12 years): counts are `25`, `48`, `55`, `54`, and median ages rise from `38`/`36` to `44`/`45.5` (vs. `54` for code `5`), suggesting increasing tenure brackets, **but the exact year boundaries for codes 1, 2, 3, and 4 could not be verified**.
  - `AWLS_sobrecarga` (`workload_fit_score`): assumed higher = *more manageable workload* based on Areas of Worklife Survey (AWS) scoring convention and its negative correlation with exhaustion (*r* ≈ −0.56).
  - `MBI_GS_Total_corregida` (`burnout_high_flag`): treated as `1` = scored high on burnout measures, `0` = did not score high. This is a self-reported survey threshold, **not** a medical diagnosis.
  - Exact labels for `Residencia`, `Estado_Civil`, `Convivencia`, raw `Contrato` sub-codes `2–4`, and individual `Intencion_abandono` codes are **not guessed**.
- Because `TIC_Uso` and `TIC_Aptitudinal` are structurally missing for 199 of 200 administrative staff, they are **excluded** from the cleaned 15-column analysis file rather than filled with averages.

---

## The 15 Columns Used in the App (`data/cleaned_survey.csv`)

| Clean Name | Raw Column | Plain-English Meaning | Direction | Label Status |
|---|---|---|---|---|
| `employee_id` | `ID` | Anonymised participant ID *(hidden in app preview table)* | — | Direct |
| `sex` | `Sexo` | Female / Male | — | Verified |
| `age` | `Edad` | Age in years (23–70) | — | Direct |
| `job_type` | `Puesto` | Academic & Research vs. Administrative & Service | — | Verified |
| `contract_status` | `Contrato_rec` | Permanent vs. Temporary / Other | — | Verified (sub-codes 2–4 not detailed) |
| `seniority_group` | `Antigüedad_rec` | Under 12 years vs. 12+ years | — | Verified split (**sub-codes 1–4 unverified**) |
| `technostress_score` | `Tecnoestrés` | Stress from work technology (0–6) | Higher = worse | Direct |
| `perceived_stress_score` | `PSS_Total` | How overloaded or uncontrollable life felt recently (0–40) | Higher = worse | Direct |
| `burnout_exhaustion` | `MBI_GS_Agotamiento` | Feeling emotionally drained by work (0–6) | Higher = worse | Direct |
| `burnout_cynicism` | `MBI_GS_Cinismo` | Feeling detached or negative toward work (0–6) | Higher = worse | Direct |
| `burnout_high_flag` | `MBI_GS_Total_corregida` | `1` = scored high on burnout measures, `0` = did not | 1 = higher risk score | **Assumed** cutoff wording |
| `distress_score` | `GHQ_Total` | Short-term emotional distress (0–36) | Higher = worse | Direct |
| `workload_fit_score` | `AWLS_sobrecarga` | How manageable the workload feels (3–15) | Higher = better | **Assumed** (AWS convention + *r* ≈ −0.56) |
| `resilience_score` | `CDRISC_total` | Ability to bounce back from stress (0–40) | Higher = better | Direct |
| `job_satisfaction_score` | `SL_total` | Overall job satisfaction (15–105) | Higher = better | Direct |
