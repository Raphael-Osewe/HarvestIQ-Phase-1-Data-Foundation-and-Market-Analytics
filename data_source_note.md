# Data Source Note

## Source

Required public market data source: Agmarknet market data, as specified in the Bhavani Turmeric Traders BRD and LogicVeda Public Market Data Guide.

Approved sources investigated:
- CEDA Agri-Market Data
- Government of India Open Government Data platform
- Agmarknet/e-NAM public market interfaces

On 30 December 2026, the Government of India Open Government Data platform was successfully queried for Turmeric for the required client period of 1 December 2025 through 30 November 2026.

The official preview returned:
- Erode district, Tamil Nadu: 353 Turmeric price records
- Nizamabad district, Telangana: 376 Turmeric price records

The preview included arrival date, market, commodity, variety, grade, minimum price, maximum price, and modal price. Nizamabad records included Finger and Bulb varieties.

The preview confirms that current public price records exist for both required districts. However, the preview does not establish the required arrival quantities.

## Download Date

No current public source file has been successfully downloaded.

The current Government of India records were accessed and verified through the public preview on 30 December 2026. The normal file-download route required account verification, but the phone verification code was not received.

A direct Government of India XML publisher endpoint was also tested. It was accessible, but its records were dated 2023 and therefore were not used for the required 2025-2026 period.

## Markets and Commodity

Commodity: Turmeric

Markets required by the BRD:
- Erode
- Nizamabad

Required period: 1 December 2025 through 30 November 2026.

The BRD requires daily modal prices and arrivals for both markets.

## Missing Days

Not yet calculated because the complete current public files for Erode and Nizamabad could not be downloaded. Missing market days must be calculated from the obtained public data and documented separately for each market rather than silently filled.

## Public Data Integrity

No public source file has been manually edited.

The required checksum verification has not yet been completed because the current public files could not be downloaded. Once obtained, the original files must be preserved exactly as downloaded and their SHA-256 checksums recorded before and after processing to verify that the source files remain unchanged.

## Blocker

Current official price records for both required districts were successfully verified through the Government of India public preview, but the raw current-period files and required arrival quantities have not yet been obtained.

The normal download route was blocked by account phone-verification issues. Other approved/public routes investigated either did not return the required combination, required authorization, had unusable filtering, returned an access error, or exposed an outdated 2023 dataset.

The access issues were reported to the team and mentor before the Week 3 deadline. No unverified data, arrival quantities, missing-day results, download dates, or checksum values have been fabricated.

## 31 December 2026 Follow-up

The Government of India Open Government Data preview was checked again for the required period of 1 December 2025 through 30 November 2026.

For Tamil Nadu, Erode district, and Turmeric, the preview returned 353 records. Visible records included Chithode APMC, Local grade, and Other variety, with arrival date, minimum price, maximum price, and modal price fields.

The Government of India preview therefore continues to confirm that current-period Turmeric price records are available for Erode. The preview does not provide the required arrival quantity field.

The download option was also tested again. Downloading the original public file remains blocked by the site's account/phone-verification requirement, so no raw Government of India file was saved or modified.

CEDA Agri-Market Data was also retried as an approved alternative source. The required Turmeric, Tamil Nadu, and Erode filters were available, but the date controls did not retain the required 2025-2026 range after repeated attempts and a browser refresh.

No preview records have been manually converted into a raw source file. Missing-market-day calculations and SHA-256 checksum verification remain pending until the complete original public files can be obtained.
