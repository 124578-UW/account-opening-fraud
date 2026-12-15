# The columns, in plain English

Each row is **one person applying to open a bank account**. The bank has to decide: approve, or stop and check.

Some values are hidden codes (like `BA`, `CA`) because the bank anonymized them for privacy. We can't know what they mean, only whether they're risky.

## The answer
| Column | Plain English |
|---|---|
| `fraud_bool` | **The answer we're trying to predict.** 1 = this application turned out to be fraud. 0 = a real customer. |
| `month` | Which month (0 to 7) the application came in. Used to split past vs future, not as a clue. |

## Who the person says they are
| Column | Plain English |
|---|---|
| `customer_age` | Age, rounded to the decade (20 = 20s, 30 = 30s...). |
| `income` | Income bracket, from 0.1 (lowest 10%) to 0.9 (highest 10%). |
| `employment_status` | Type of employment, hidden code CA to CG. |
| `housing_status` | Housing situation (own, rent, etc.), hidden code BA to BG. |
| `current_address_months_count` | How many months they've lived at their current address. |
| `prev_address_months_count` | How many months they lived at their previous address. Often unknown. |
| `bank_months_count` | How old their previous bank account is, in months. Often unknown. |
| `has_other_cards` | 1 = already has other cards with this bank. |

## Contact details
| Column | Plain English |
|---|---|
| `email_is_free` | 1 = a free email like Gmail or Yahoo. 0 = a paid or work email. |
| `name_email_similarity` | How much the email looks like their name. `john.smith@...` for John Smith ≈ 1. `xk72q@...` ≈ 0. |
| `phone_home_valid` | 1 = gave a working home phone number. |
| `phone_mobile_valid` | 1 = gave a working mobile number. |

## What they're asking for
| Column | Plain English |
|---|---|
| `proposed_credit_limit` | The credit limit they asked for. |
| `intended_balcon_amount` | How much money they plan to put in when opening. Often unknown. |
| `payment_type` | Type of payment plan, hidden code AA to AE. |

## How they applied
| Column | Plain English |
|---|---|
| `source` | `INTERNET` = website, `TELEAPP` = over the phone. |
| `device_os` | Computer or phone system they used: windows, macintosh, linux, other. |
| `session_length_in_minutes` | How long they spent on the application. |
| `keep_alive_session` | 1 = ticked "keep me logged in". |
| `foreign_request` | 1 = applied from a different country than the bank's. |
| `days_since_request` | Days between starting the request and submitting it. |

## Red-flag counters ("have we seen this before?")
These count how often the **same details** showed up recently. Fraudsters reuse things.

| Column | Plain English |
|---|---|
| `device_distinct_emails_8w` | How many **different emails** applied from **this same device** in the last 8 weeks. 1 = normal. 2 = one device, several identities. |
| `date_of_birth_distinct_emails_4w` | How many different emails applied with **this same birthday** in the last 4 weeks. |
| `zip_count_4w` | How many applications came from **this zip code** in the last 4 weeks. |
| `bank_branch_count_8w` | How many applications went to **this branch** in the last 8 weeks. |
| `device_fraud_count` | Past fraud on this device. Always 0 in this file, so useless. |

## How busy the bank was
These describe **the bank's overall traffic**, not the person.

| Column | Plain English |
|---|---|
| `velocity_6h` | Average applications per hour, across the whole bank, over the last 6 hours. |
| `velocity_24h` | Same, last 24 hours. |
| `velocity_4w` | Same, last 4 weeks. |

## The bank's own score
| Column | Plain English |
|---|---|
| `credit_risk_score` | The bank's existing risk score. Higher = riskier. |

## "Unknown" values
A value of **-1** (or any negative number in `intended_balcon_amount` and `session_length_in_minutes`) means **"we don't know"**, not a real number. Our loader turns these into blanks and adds a yes/no column `<name>_missing`.
