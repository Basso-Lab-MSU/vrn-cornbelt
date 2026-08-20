###
# Generate LMM and associated Supplementary Figures and Tables for:
# 
# Plants as sensors: A scalable subfield nitrogen management reduces fertilizer use
# without a yield penalty across the US Corn Belt.
# 
# Inputs:
#     Source_Data.xlsx
#     Sheet: Test_Box
# 
# Outputs:
#     Supplementary Figures 5-7
#     Supplementary Tables 2-10
###

# Install and load packages
library(dplyr)
library(ggplot2)
library(gridExtra)
library(lmerTest)
library(performance)
library(emmeans)
library(readxl)

###########
# Repository directories
library(rstudioapi)

SCRIPT_DIR <- dirname(getSourceEditorContext()$path)
REPO_DIR <- dirname(SCRIPT_DIR)

DATA_FILE <- file.path(REPO_DIR, "data", "Source_Data.xlsx")
OUT_DIR <- file.path(REPO_DIR, "figures")

# Create output directory if needed
if (!dir.exists(OUT_DIR)) {
  dir.create(OUT_DIR, recursive = TRUE)
}

###########
# Read and format the data

# Load de-identified test-box data used for manuscript analyses
data <- read_excel(DATA_FILE, sheet = "Test_Box")

# Yield stability zone codes:
# UNDEP = Unstable Depression (UD)
# UNOTH = Unstable Slope (US)
# UNHIL = Unstable Hilltop (UH)
# LS    = Low-Stable
# MS    = Medium-Stable
# HS    = High-Stable
data$YSZ <- dplyr::recode(
  data$`Stability Zone`,
  "Unstable Depression" = "UNDEP",
  "Unstable Slope"      = "UNOTH",
  "Unstable Hilltop"    = "UNHIL",
  "Low & Stable"        = "LS",
  "Medium & Stable"     = "MS",
  "High & Stable"       = "HS"
)

data$YSZ <- factor(
  data$YSZ,
  levels = c("UNDEP", "UNOTH", "UNHIL", "LS", "MS", "HS")
)

data$PublicFarmerID <- factor(data$PublicFarmerID)
data$PublicFieldID <- factor(data$PublicFieldID)

# Supplementary Fig. 5
# Assess distributional assumptions for the response variable
# (yield) using a Q-Q plot and histogram.
png(filename = file.path(OUT_DIR, "Supp_Fig5a.png"), width = 480, height = 480)
qqnorm(data$yield_kg)
qqline(data$yield_kg, col = "red")
dev.off()
# Histogram
png(filename = file.path(OUT_DIR, "Supp_Fig5b.png"), width = 480, height = 480)
hist(data$yield_kg, xlab="Yield (kg/ha)", main="Histogram of Response Variable", xlim = c(0, 20000))
dev.off()

###############
# Supplementary Table 2
# Compare candidate random-effects structures.
# Fixed effects remain identical across models, allowing
# REML-based likelihood ratio tests and AIC comparisons.

# Base Model
model1 <- lmer(yield_kg ~ YSZ * N_kg_total_centered +
                 (1 | PublicFieldID:Year),
               # control = lmerControl(optimizer = "bobyqa"), 
               REML = TRUE,
               data = data)

# Crossed random intercepts for Field and Year
model2 <- lmer(yield_kg ~ YSZ * N_kg_total_centered +
                  (1 | PublicFieldID)
                + (1 | Year)
                + (1 | PublicFieldID:Year),
               # control = lmerControl(optimizer = "bobyqa"), 
               REML = TRUE,
               data = data)


# Crossed random intercepts for Farmer, Field, and Year
model3 <- lmer(yield_kg ~ YSZ * N_kg_total_centered +
                  (1 | PublicFarmerID)
                + (1 | PublicFieldID)
                + (1 | Year)
                + (1 | PublicFieldID:Year),
                # control = lmerControl(optimizer = "bobyqa"), 
                REML = TRUE,
                data = data)

# Crossed random intercepts for State, Farmer, Field, and Year
model4 <- lmer(yield_kg ~ YSZ * N_kg_total_centered +
                  (1 | State)
                + (1 | PublicFarmerID)
                + (1 | PublicFieldID)
                + (1 | Year)
                + (1 | PublicFieldID:Year),
                # control = lmerControl(optimizer = "bobyqa"), 
                REML = TRUE,
                data = data)

### Compare the 4 valid models. 
anova(model1, model2, model3, model4, test = "LRT")
AIC(model1, model2, model3, model4)

### Diagnostics (singularity and variance correlation)
isSingular(model1); VarCorr(model1)
isSingular(model2); VarCorr(model2)
isSingular(model3); VarCorr(model3)
isSingular(model4); VarCorr(model4)

##########
final_model <- model3

# Supp. Table 3
# Report variance correlation in percentage.
# These indicate the perecntage/proportion of variance in yield
var_props <- function(m) {
  vc <- as.data.frame(VarCorr(m))
  rand <- subset(vc, var1 == "(Intercept)" & is.na(var2), c(grp, vcov))  # variances
  names(rand) <- c("group", "var")
  v_res <- sigma(m)^2
  v_all <- c(setNames(rand$var, rand$group), Residual = v_res)
  round(100 * v_all / sum(v_all), 2)  # percentages
}
var_props(final_model)

# Check the Nakagawa's R2
performance::r2_nakagawa(final_model)  # marginal (fixed) and conditional (fixed+random)                 

# LMM Model Results
summary(final_model) # results are relative to reference zone

# Supp. Table 4
# Perform Type III ANOVA. 
# If you use car library "Anova", it will be the Wald test instead of Satterthwaite.
anova(final_model, type = "III")

# Supplementary Fig. 6
# Residual diagnostics for the final mixed-effects model.
# Plot Pearson residuals versus fitted values overall and by YSZ.
mf  <- model.frame(final_model)
res <- resid(final_model, type = "pearson")   # standardized residuals
fit <- fitted(final_model)

df_resfit <- cbind(mf, .res = res, .fit = fit)

p_res_fit <- ggplot(df_resfit, aes(x = .fit, y = .res)) +
  geom_hline(yintercept = 0, linetype = "dashed", color = "grey50") +
  geom_point(alpha = 0.25, size = 1) +
  geom_smooth(se = FALSE, method = "loess", span = 0.9, linewidth = 0.9) +
  labs(x = "Fitted values", y = "Pearson residuals",
       # color = "YSZ",
       title = "Residuals vs Fitted") +
  theme_bw(base_size = 13) +
  theme(legend.position = "bottom")
ggsave(file.path(OUT_DIR, "Supp_Fig6a.png"), p_res_fit, width = 6.5, height = 4.6, dpi = 600)

# Residuals vs Fitted by YSZ (faceted)
# Saves a single PNG with one panel per YSZ
# Build plotting data from the model
df_plot <- data.frame(YSZ = mf$YSZ, Fitted = fit, Residual = res)
# Ensure YSZ order if you have a preferred sequence
df_plot$YSZ <- factor(
  df_plot$YSZ,
  levels = c("HS", "MS", "LS", "UNDEP", "UNOTH", "UNHIL"),
  labels = c("HS", "MS", "LS", "UD", "US", "UH")
)
p_rs <-
  ggplot(df_plot, aes(x = Fitted, y = Residual)) +
    geom_hline(yintercept = 0, color = "grey60", linewidth = 0.6) +
    geom_point(alpha = 0.6, size = 1.5) +
    # Optional: add a loess smooth per facet to eyeball heteroscedasticity/trend
    geom_smooth(method = "loess", se = FALSE, color = "steelblue", linewidth = 0.7) +
    facet_wrap(~ YSZ, scales = "free_x") +
    labs(title = "Residuals vs Fitted by YSZ",
         x = "Fitted values",
         y = "Pearson residuals") +
    theme_bw(base_size = 12) +
    theme(panel.grid.minor = element_blank(),
          strip.background = element_rect(fill = "grey95", color = "grey80"))
ggsave(file.path(OUT_DIR, "Supp_Fig6b.png"), p_rs, width = 6.0, height = 4.6, dpi = 600)


###########
# Supplementary Tables 5 and 6
# Estimate zone-specific yield response slopes with respect to
# N_kg_total_centered and perform Tukey-adjusted pairwise comparisons.
tr <- emtrends(final_model, ~ YSZ, var = "N_kg_total_centered")
summary(tr)
test(tr) 
pairs(tr, adjust = "tukey") 

#########
# Restrict subsequent analyses to stable zones (HS, MS, LS)
# to evaluate responses at a common highest N rate.
stable_levels <- c("HS","MS","LS")
data_st <- data %>%
  filter(YSZ %in% stable_levels) %>%
  mutate(
    YSZ = factor(YSZ, levels = stable_levels),
    FieldYear = paste(PublicFieldID, Year, sep=":")
  )

####
# --- For each FieldYear, find the intersection of N values across HS/MS/LS
common_sets_st <- data_st %>%
  group_by(FieldYear, YSZ) %>%
  summarise(N_set = list(sort(unique(N_kg_total_centered))), .groups = "drop") %>%
  group_by(FieldYear) %>%
  summarise(
    N_common     = list(Reduce(intersect, N_set)),
    n_common     = length(N_common[[1]]),
    N_common_top = if (n_common > 0) max(N_common[[1]]) else NA_real_,
    .groups = "drop"
  ) %>%
  filter(!is.na(N_common_top))

# --- Create covariate with 0 = common top N within each Field–Year
data_ct <- data_st %>%
  inner_join(common_sets_st %>% select(FieldYear, N_common_top, n_common), by = "FieldYear") %>%
  mutate(N_commonTop0 = N_kg_total_centered - N_common_top)
###

# --- LMM for inference at the common top (N_commonTop0 = 0)
model_st_top <- lmer(
  yield_kg ~ YSZ * N_commonTop0 +
    (1 | PublicFarmerID) + (1 | PublicFieldID) + (1 | Year) + (1 | PublicFieldID:Year),
  REML = TRUE, data = data_ct
)

# Supplementary Tables 7 and 8
# Estimate zone-specific yield response slopes relative to the
# highest common N rate within each field-year and compare slopes
# among stable zones.
tr_top <- emtrends(
  model_st_top, ~ YSZ, var = "N_commonTop0",
  data = data_ct %>% filter(n_common >= 2)  # need >=2 common levels for stable slope
)
# Supplementary Table 7
summary(tr_top)  
test(tr_top)    
# Supplementary Table 8
pairs(tr_top, adjust = "tukey")  

# Supplementary Tables 9 and 10
# Estimate marginal means at the highest common N rate and perform
# Tukey-adjusted pairwise comparisons among stable zones.

# Supplementary Table 9
# Marginal means evaluated at N_commonTop0 = 0
# (the highest common N rate).
emm_top <- emmeans(model_st_top, ~ YSZ, at = list(N_commonTop0 = 0))
emm_top
# Supplementary Table 10
# Tukey-adjusted pairwise comparisons among marginal means.
pairs(emm_top, adjust = "tukey")  


# Supplementary Fig. 7
# Plot estimated marginal means of yield at the highest common
# N rate within each field-year for stable yield stability zones.
# Error bars indicate 95% confidence intervals and letters denote
# Tukey-adjusted group differences.
model_st_inc <- lmer(
  yield_kg ~ YSZ * N_kg_total_centered +
    (1 | PublicFarmerID) + (1 | PublicFieldID) + (1 | Year) + (1 | PublicFieldID:Year),
  REML = TRUE, data = data_st
)

# --- Safe grid (global intersection across HS/MS/LS)
rng_st <- data_st %>%
  group_by(YSZ) %>%
  summarise(minN = min(N_kg_total_centered, na.rm = TRUE),
            maxN = max(N_kg_total_centered, na.rm = TRUE), .groups = "drop")
global_min <- max(rng_st$minN)
global_max <- min(rng_st$maxN)
N_grid <- seq(global_min, global_max, length.out = 200)

# --- EMMs on the grid
emm_grid <- emmeans(
  model_st_inc, ~ YSZ | N_kg_total_centered,
  at = list(N_kg_total_centered = N_grid),
  type = "response"
)
emm_df <- as.data.frame(emm_grid) %>%
  dplyr::rename(
    N_increase = N_kg_total_centered,
    mean = emmean, lwr = lower.CL, upr = upper.CL
  )

emm_top_df <- as.data.frame(emm_top) %>%
  dplyr::rename(mean = emmean, lwr = lower.CL, upr = upper.CL)
emm_top_df$letters <- c("LS" = "c", "MS" = "b", "HS" = "a")[as.character(emm_top_df$YSZ)]

mycolors <- c(LS = "#F0E442", MS="#33a02c", HS="#0072b2")
p2 <- ggplot(emm_top_df, aes(x = YSZ, y = mean, color = YSZ)) +
  geom_point(size = 3) +
  geom_errorbar(aes(ymin = lwr, ymax = upr), width = 0.18, linewidth = 0.9) +
  
  geom_text(aes(label = letters, y = upr + 300),  # <- key line
            color = "black", size = 5) +
  
  scale_color_manual(values = mycolors) +
  labs(
    x = "YSZ",
    y = "Predicted yield (kg ha⁻¹)",
  ) +
  theme_bw(base_size = 14) +
  theme(
    legend.position = "none",
    plot.title = element_text(hjust = 0.5)
  )
p2

ggsave(file.path(OUT_DIR, "Supp_Fig7.png"), p2, width = 4.8, height = 4.6, dpi = 600)


