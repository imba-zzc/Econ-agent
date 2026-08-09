# Data Sources

Use official sources whenever possible. Prefer FRED/ALFRED for quick series
access, then provider-native APIs when exact release tables or survey details
matter.

## International Provider Choice

- World Bank: broad cross-country development, poverty, population, and growth
  indicators.
- IMF: WEO projections, fiscal/debt measures, and international macro series.
- OECD: harmonized member-country statistics using dataset-native SDMX keys.
- Eurostat: official EU, euro-area, and member-state statistics using dataset
  codes and dimension filters.

Call `route_economic_data` when geography, frequency, vintage, or source
authority is material. Use provider-native IDs and make cross-provider fallback
mappings explicit.

## Inflation

- `CPIAUCSL`: CPI, all urban consumers
- `CPILFESL`: Core CPI
- `CUSR0000SAH1`: CPI shelter
- `CUSR0000SACL1E`: CPI commodities less food and energy
- `PCEPI`: PCE price index
- `PCEPILFE`: Core PCE price index

## Labor Market

- `UNRATE`: Unemployment rate
- `PAYEMS`: Total nonfarm payrolls
- `CIVPART`: Labor force participation rate
- `JTSJOL`: Job openings
- `CES0500000003`: Average hourly earnings, private

## Activity

- `GDP`: Nominal GDP
- `GDPC1`: Real GDP
- `INDPRO`: Industrial production
- `RSAFS`: Advance retail sales
- `HOUST`: Housing starts

## Financial Conditions

- `FEDFUNDS`: Effective federal funds rate
- `DGS2`: 2-year Treasury yield
- `DGS10`: 10-year Treasury yield
- `T10Y2Y`: 10-year minus 2-year Treasury spread
- `HLWREALRT`: Holston-Laubach-Williams real-time r-star estimate
- `NFCI`: Chicago Fed National Financial Conditions Index
- `ANFCI`: Chicago Fed Adjusted National Financial Conditions Index
- `MORTGAGE30US`: 30-year fixed mortgage rate

## Vintage Rule

Use vintage data when the question asks:

- what policymakers or forecasters knew at a past date
- whether data revisions changed the story
- how real-time forecast performance differs from latest-data backtests
