---
slug: us-austria-tax-treaty-investors
title: "US-Austria Tax Treaty: Complete Guide for Investors (2027)"
description: "How the US-Austria tax treaty affects Austrian investors - withholding rates, REIT treatment, Pensionskasse benefits, and W-8BEN filing."
pubDate: 2026-05-31
updatedDate: 2026-08-04
author: "Tzion Sigron"
categories: ["Taxes"]
tags:
  - "US Austria tax treaty 2027"
  - "Austrian investor US stocks"
  - "W-8BEN Austria"
  - "US dividends Austria withholding"
  - "double taxation Austria US"
  - "Austrian KESt foreign tax credit"
  - "US stocks from Austria"
  - "Pensionskasse US dividends"
  - "REIT Austria withholding"
heroImage: "/images/blog/taxes/us-austria-tax-treaty-investors.webp"
heroImageWidth: 840
heroImageHeight: 560
draft: false
readingTime: "14 min read"
featured: false
schema:
  faq:
    - question: "Does the US-Austria treaty apply to ETFs?"
      answer: "Yes. Dividends from US-listed ETFs (SPY, VTI, QQQ, etc.) are treated as US-source dividends subject to the 15% treaty rate with a valid W-8BEN. ETFs domiciled in Ireland or Luxembourg (UCITS ETFs) are not US-source - they may distribute dividends with different withholding depending on their domicile and the treaties Ireland or Luxembourg have with their own holdings."
    - question: "Do I need to file a tax return in Austria for US investment income?"
      answer: "If your Austrian broker (Inlandsverwahrer) handles your account, KeSt is deducted automatically and you typically do not need to include investment income in your tax return. If you use a foreign broker (Auslandsverwahrer), you must file an E1 return and declare all foreign investment income using Form E1kv."
    - question: "What is the Austrian Steuernummer and do I need it for the W-8BEN?"
      answer: "The Steuernummer is your Austrian tax identification number assigned by the Finanzamt. Include it in your W-8BEN where it asks for a \"Foreign tax identifying number.\" If you do not yet have one, apply at your local Finanzamt. It is required for the W-8BEN to be complete."
    - question: "What if a dividend arrives before my W-8BEN is filed?"
      answer: "Your broker withholds 30%. Reclaiming the 15% gap between the 30% withheld and the 15% treaty rate means filing Form 1040-NR with the IRS yourself, or paying a reclaim service to do it. The Austrian credit applies only up to the treaty rate - the excess 15% is recoverable only from the US side."
    - question: "Are capital gains from selling US stocks taxable in the US?"
      answer: "No, for portfolio investors holding less than 10% of the company. Under Article 13 of the treaty, gains from securities held as investments are taxable only in Austria. Austrian KeSt of 27.5% applies."
    - question: "How does the treaty interact with UCITS ETFs?"
      answer: "If you invest in US markets through Irish-domiciled UCITS ETFs (e.g., iShares Core S&P 500 UCITS ETF), the US withholding situation is different: the UCITS fund itself receives US dividends with a 15% US withholding (under the US-Ireland treaty) at the fund level, and then distributes dividends to you. Austrian KeSt applies to distributions you receive. The US-Austria treaty does not directly reduce your withholding further because the income passes through an Irish fund. UCITS ETFs can be more tax-efficient for Austrian investors in some situations - specifically when the ETF accumulates (reinvests) dividends rather than distributing them."
    - question: "Is the US-Austria treaty currently under renegotiation?"
      answer: "According to PWC's Austria Tax Summary (2026), the treaty is currently under revision negotiations. Changes could affect withholding rates and provisions in future years. Consult a current source or tax advisor before making significant decisions based on the current treaty rates."
    - question: "How does Austria's treaty compare to other major US treaties?"
      answer: "Austria's 15% portfolio dividend rate and 0% interest rate match the US-UK treaty and are more favorable than the US-Australia treaty's 10% interest withholding. It is less favorable than the US-China treaty, which offers a flat 10% dividend rate, but Austria's KESt credit system and Pensionskasse exemption give it structural advantages China's domestic tax treatment does not match. For a similar Central European comparison, the US-Canada treaty and its RRSP provisions take a different approach entirely."
---


<!-- ADSENSE / AFFILIATE PLACEHOLDER
     Position: Top of article, before content
     Recommended: Responsive AdSense display unit or broker affiliate banner ([IBKR](/best-brokers/interactive-brokers-review-2027-the-best-broker-for-international-investors/))
     Replace this comment block with your AdSense tag or affiliate banner HTML -->

If you live in Austria and invest in US stocks, ETFs, or REITs, the tax treaty between the United States and Austria directly determines how much of your [investment income](/taxes/taxes-us-dividends-foreign-investors/) you actually keep. The treaty sets the maximum withholding rates the US can apply to your income at source - and it is significantly better than the 30% default that applies without a valid [W-8BEN](/taxes/w8ben-form-non-us-investors/) on file.

This guide covers what the treaty actually says, how it applies to individual investors resident in Austria (regardless of nationality), the Austrian KESt credit system that prevents double taxation, and the specific situations where the treaty delivers its greatest benefits - including Pensionskassen and the REIT exception that catches many investors off guard.

> **Who this guide is for:** Investors who are tax residents of Austria and earn income from US securities. The treaty benefits apply based on tax residency in Austria, not Austrian citizenship. A French national living in Vienna as a tax resident qualifies. An Austrian citizen living in Germany does not - they would need to use the [US-Germany treaty](/taxes/us-germany-tax-treaty-investors/) instead.

---

## The Headline Numbers for Austrian Investors

The Convention between the United States and the Republic of Austria for the Avoidance of Double Taxation and the Prevention of Fiscal Evasion with Respect to Taxes on Income was signed in Vienna on May 31, 1996. It replaced an earlier 1956 treaty and has been in force since 1998.

| Income type | Default US withholding | Treaty rate (Austria resident) | Article |
|---|---|---|---|
| Portfolio dividends (individual, <10% holding) | 30% | **15%** | Art. 10 |
| Direct investment dividends (company, >=10% holding) | 30% | **5%** | Art. 10 |
| REIT dividends (individual, <10% REIT holding) | 30% | **15%** | Art. 10 |
| REIT dividends (individual, >=10% REIT holding) | 30% | **30%** (no reduction) | Art. 10 |
| Interest | 30% | **0%** | Art. 11 |
| Royalties (general) | 30% | **0%** | Art. 12 |
| Royalties (film/broadcast) | 30% | **10%** | Art. 12 |
| Capital gains (portfolio securities) | 0% | **0%** | Art. 13 |

*Source: US-Austria Income Tax Convention (1996), IRS treaty text; PWC Tax Summaries Austria; verified May 2026.*

---

## Dividends: The 15% Treaty Rate

For individual investors holding less than 10% of a US company's voting stock - which describes virtually every retail investor - the treaty caps US withholding on dividends at **15%**, down from the 30% default.

This applies to dividends from US corporations including dividend-paying stocks and ETFs that hold US equities. The 15% rate is achieved by filing a valid W-8BEN form with your broker. Most major brokers operating in Austria - [Interactive Brokers](/best-brokers/interactive-brokers-review-2027-the-best-broker-for-international-investors/), Trading 212, Lightyear, and others - apply the treaty rate automatically when a W-8BEN is on file. If you haven't opened a US-accessible account yet, see our guide to [opening a US brokerage account as a non-resident](/best-brokers/how-to-open-a-us-brokerage-account-as-a-non-resident-2027-guide/), or compare platforms in our [best brokers for international investors](/best-brokers/best-brokers-international-investors-2027/) roundup.

Without a W-8BEN: 30% withheld. With a valid W-8BEN: 15% withheld. The difference on a €10,000 annual dividend is €1,500 per year - money that is yours under the treaty but that you forfeit without the form. On top of withholding, converting between EUR and USD adds its own cost layer; see our [multi-currency accounts guide](/us-investing/multi-currency-investment-accounts/) for how to minimize it.

**What happens to the 15% in Austria?**

Austria taxes investment income under the Kapitalertragsteuer (KESt) at a flat rate of **27.5%** on dividends and capital gains from securities. When you receive a US dividend with 15% already withheld, the Austrian tax system allows you to credit that 15% against your Austrian KESt liability.

The practical calculation on a €100 gross US dividend:
- US withholding (15%): €15 withheld at source
- Net received in account: €85
- Austrian KESt due (27.5% of €100 gross): €27.50
- Foreign tax credit (15%): -€15.00
- Net Austrian KeSt to pay at filing: **€12.50**
- Combined effective tax rate on the dividend: **27.5%**

The credit eliminates double taxation on the 15% US withholding. The remaining 12.5% difference between 27.5% (Austrian rate) and 15% (US treaty rate) is paid in Austria. Total tax: 27.5% - exactly what you would pay on domestic Austrian dividends.

Declare the foreign dividend income on Form E1 (main Austrian tax return) and the withholding tax credit on Form E1kv (investment income supplement). Your broker's annual statement provides the necessary figures.

---

<!-- ADSENSE / AFFILIATE PLACEHOLDER
     Position: Mid-article, after dividends section
     Recommended: Contextual AdSense unit or broker comparison affiliate
     Replace this comment block with your AdSense tag or affiliate banner HTML -->

---

## Interest: 0% Withholding Under the Treaty

Article 11 of the US-Austria treaty exempts US-source interest from withholding entirely. The treaty rate on interest is **0%**.

In practice, this matters most for:
- US Treasury bonds held directly or through Treasury ETFs
- US corporate bond ETFs (e.g., iShares Core US Aggregate Bond ETF)
- Money market funds paying interest on US instruments

This 0% rate applies only to interest, not dividends - leveraged equity ETFs like [TQQQ](/taxes/tqqq-tax-international-investors/) still fall under the 15% dividend rate discussed above.

With a valid W-8BEN on file, US interest income arrives in your account with zero withholding. Austrian KeSt of 27.5% applies on the Austrian side, but there is no US tax to credit against it - the US simply does not tax this income under the treaty.

This is one of the most favorable provisions in the treaty for fixed-income investors. Bond interest that would cost 30% under the default rules costs nothing at the US level under the treaty.

---

## Capital Gains: No US Tax on Portfolio Securities

Article 13 of the treaty is clear for portfolio investors: gains from the sale of shares or other securities where the investor holds less than 10% of the company are taxable only in the investor's country of residence - Austria.

This means:
- No US tax on selling US stocks or ETFs
- No withholding at the point of sale
- Austrian KeSt of 27.5% applies on the gain in Austria (at filing, or via your Austrian depotbank if it handles KeSt automatically)

The treaty aligns with the general rule for portfolio investors: the US only has taxing rights over capital gains from US real property or sales of interests in US real property companies (including REITs under certain conditions - covered below). For a real example of how holding periods and volatility play out over years, see our [TQQQ recovery case study](/case-study/from-minus-70-to-plus-492k-real-tqqq-recovery-case-study/).

---

## REIT Dividends: The Exception That Matters

This is where the treaty delivers a less favorable result than investors often expect - and it is a specific provision worth understanding before building an income portfolio around US REITs.

The 1996 US-Austria treaty was negotiated after the US began including REIT-specific provisions in its tax treaties. Under Article 10(3) of the convention, REIT dividend treatment depends on the investor's ownership stake:

**Individual investor holding less than 10% of a publicly traded REIT:**
The 15% treaty rate applies. REIT ordinary dividends are capped at 15% withholding - the same as regular corporate dividends for this investor category.

**Investor holding 10% or more of a REIT:**
No treaty reduction applies. The full 30% withholding rate applies to REIT dividends.

For retail investors - holding a few hundred or thousand shares of Realty Income or VNQ in a personal account - you are well below 10% ownership and the 15% rate applies. The 10%+ threshold is irrelevant for individual portfolio investors. If you're weighing REITs against ordinary dividend stocks for an Austrian portfolio, see our [REITs vs dividend stocks comparison](/strategies/reits-vs-dividend-stocks/) and our [best high-yield ETFs guide](/strategies/best-high-yield-etfs-2027/).

**What this means in practice:**

A €100 gross REIT dividend for an Austrian retail investor:
- US withholding (15%): €15
- Net received: €85
- Austrian KeSt (27.5%): €27.50
- Foreign tax credit: -€15.00
- Net Austrian tax to pay: €12.50
- Combined effective rate: **27.5%**

The REIT dividend is taxed at the same effective Austrian rate as any other dividend. The difference from many other non-US investors is the REIT-specific provision: some treaties negotiated before the US added REIT clauses provide even lower rates on REIT dividends, while others negotiated later apply the full 30%. Austria sits in the middle - 15% for retail investors, 30% for significant holders.

---

## Pensionskassen: The 0% Withholding Benefit

This is where Austrian tax residents with occupational pension savings gain a significant structural advantage.

The US-Austria treaty's technical explanation (US Treasury, 1996) explicitly confirms that pension funds established under Austrian law qualify as treaty residents and can claim treaty benefits. This includes Austrian Pensionskassen - the occupational pension funds that hold investments on behalf of beneficiaries.

Under Article 10(3) of the treaty, dividends paid to pension funds may be exempt from US withholding entirely - 0% - when the pension fund is the beneficial owner of the shares and meets the treaty's residence and qualification requirements.

**What this means for investors with a Pensionskasse:**

If your Austrian employer contributes to a Pensionskasse and that fund holds US equities (which most major Austrian Pensionskassen do, as part of diversified international portfolios), the dividends received by the fund from US companies are subject to 0% US withholding rather than 15%.

The benefit compounds over a long investment horizon: a pension fund holding $500,000 in US dividend stocks at a 3% yield receives $15,000 annually. At 15% withholding, that's $2,250 lost per year. At 0% withholding, that's $2,250 retained in the fund, compounding until distribution.

**Practical note:** The 0% rate is claimed by the Pensionskasse itself, not by the individual beneficiary. Your Pensionskasse's administrators handle the W-8EXP filing (the form used by tax-exempt foreign organizations, including pension funds) with their US custodian bank. If you are a member of a Pensionskasse, you do not need to take any action - the fund handles treaty compliance. What you can do is verify with your pension administrator that they are claiming the treaty benefit.

---

## W-8BEN: How to Claim Treaty Benefits

The W-8BEN (Certificate of Foreign Status of Beneficial Owner for United States Tax Withholding) is the form that activates treaty benefits with your US broker or custodian. The treaty rate reaches your account only once W-8BEN is on file.

**How to file:**
1. Log in to your brokerage account
2. Navigate to tax information or account settings
3. Complete the W-8BEN - it asks for your name, country of residence (Austria), tax identification number (Austrian Steuernummer or, if you have one, a US Individual Taxpayer Identification Number), and the treaty article and rate you are claiming (Article 10, 15% for dividends)
4. Submit electronically or by mail, depending on the broker

**Validity:** The W-8BEN stays valid through the end of the third calendar year following the year you sign it, or until a change in circumstances (such as moving to a different country) makes the information inaccurate. Your broker will remind you when it expires.

**Important:** W-8BEN applies to your treaty residency, not citizenship. If you are an Austrian tax resident but not an Austrian citizen, you still file W-8BEN claiming Austria as your country of residence. The treaty benefit follows residency.

**After filing:** Your broker applies the 15% withholding rate to dividends automatically. Check your next dividend statement after filing to confirm the correct rate is being applied. Interactive Brokers displays this in the tax detail section of each dividend record.

---

<!-- ADSENSE / AFFILIATE PLACEHOLDER
     Position: Mid-article, after W-8BEN section
     Recommended: Contextual AdSense unit or broker comparison affiliate
     Replace this comment block with your AdSense tag or affiliate banner HTML -->

---

## Austrian KeSt: How US Withholding Credits Work in Practice

The Austrian KeSt system at 27.5% applies to all investment income from securities - dividends, interest, and capital gains. For foreign income, the system distinguishes between two scenarios.

**If your broker is an Austrian depotbank (Inlandsverwahrer):**

Austrian banks acting as custodians for your securities are required to withhold KeSt at the source on behalf of the Austrian tax authority. They also handle the foreign tax credit automatically for income from countries with which Austria has a tax treaty. You receive the net amount after both the foreign withholding and the Austrian top-up have been applied. You do not need to declare this income separately unless you have other reasons to file a tax return.

**If your broker is a foreign depotbank (Auslandsverwahrer - e.g., Interactive Brokers EU or Degiro):**

Foreign brokers do not withhold Austrian KeSt on your behalf. You receive the income net of the US withholding only. You must declare all foreign investment income on your Austrian annual tax return (Form E1) and calculate the KeSt yourself. Use Form E1kv to declare investment income and claim the foreign tax credit.

The credit for US withholding is capped at the treaty rate (15% for dividends). If your broker withheld more than 15% - for example, because your W-8BEN expired and 30% was withheld - the Austrian credit covers only 15%, and you must reclaim the excess 15% directly from the IRS using Form 1040-NR or through a specialized tax refund service.

**Practical recommendation:** Use a broker that applies the treaty rate automatically (Interactive Brokers, Trading 212, Lightyear) and ensure your W-8BEN is current - our [Interactive Brokers vs IBKR Lite](/best-brokers/interactive-brokers-vs-ibkr-lite-for-non-us-investors/) comparison covers which account tier fits smaller portfolios. This minimizes the administrative burden of claiming credits and avoids overpayment at source.

---

## Non-Austrian Nationals Living in Austria: Does the Treaty Apply?

Yes. The US-Austria treaty applies based on tax residency, not citizenship.

If you are a French, German, Dutch, or any other non-US national who is a tax resident of Austria - meaning Austria is where you live, are registered, and pay your primary taxes - you are entitled to claim treaty benefits as an Austrian tax resident.

The key conditions are:
- You are a resident of Austria for tax purposes (typically: registered address in Austria, spending more than 183 days per year there, or having your primary center of life in Austria)
- You are not a US citizen or Green Card holder (US persons have separate rules under US domestic law)
- You are the beneficial owner of the income (not an intermediary)

An Austrian tax residency certificate (Ansässigkeitsbescheinigung), available from the Austrian tax authority (Finanzamt), is the documentation used to prove Austrian residency to a US broker if requested beyond the W-8BEN.

**What does not work:**

An Austrian citizen who has moved to Germany and become a German tax resident cannot claim the US-Austria treaty. They are now a German tax resident and should use the US-Germany treaty instead. The treaty follows current residence, not the passport you carry.

**A note for US citizens living in Austria:** the treaty's saving clause preserves the IRS's right to tax US citizens on worldwide income regardless of Austrian residency, and Austrian-domiciled funds can trigger [PFIC](/taxes/pfic-rules-international-investors/) reporting requirements that Austrian nationals do not face. If this applies to you, our [expat financial planning guide](/us-investing/expat-financial-planning-managing-investments-across-borders/) covers the broader cross-border picture.

---

## Treaty Shopping and the Limitation on Benefits Clause

The US-Austria treaty includes a Limitation on Benefits (LOB) article designed to prevent third-country residents from routing income through Austria solely to access treaty benefits.

An individual investor clears the LOB provisions without difficulty. An individual who is a tax resident of Austria and receives income from their own investment portfolio is not engaged in treaty shopping - they qualify for treaty benefits without any special analysis.

The LOB provisions are more relevant for corporate structures, holding companies, and conduit arrangements. For a private investor in Austria holding a US brokerage account in their own name, the treaty benefits apply without complication.

---

## Practical Example: Austrian Investor, US Portfolio

**Investor profile:**
- Austrian tax resident, non-Austrian national (French citizen living in Vienna)
- Portfolio: $200,000 in US equities and ETFs at Interactive Brokers (for allocation frameworks at this size, see our [step-by-step $100K guide](/us-investing/how-to-invest-100k-step-by-step-guide/))
- Annual dividend income: $6,000 (3% yield, similar to what a [JEPI, SCHD, or QYLD](/strategies/jepi-vs-schd-vs-qyld/) allocation might generate)
- Annual interest income (US Treasury ETF): $1,500
- Capital gain from selling positions: $12,000

**Tax outcome with valid W-8BEN:**

| Income | Gross | US withholding | Net received | Austrian KeSt | Credit | Net Austrian tax | Combined rate |
|---|---|---|---|---|---|---|---|
| Dividends | $6,000 | $900 (15%) | $5,100 | $1,650 (27.5%) | -$900 | $750 | 27.5% |
| Interest | $1,500 | $0 (0%) | $1,500 | $412.50 (27.5%) | $0 | $412.50 | 27.5% |
| Capital gains | $12,000 | $0 (0%) | $12,000 | $3,300 (27.5%) | $0 | $3,300 | 27.5% |
| **Total** | **$19,500** | **$900** | **$18,600** | **$5,362.50** | **-$900** | **$4,462.50** | **27.5%** |

The effective combined tax rate on all investment income is 27.5% - Austria's flat KeSt rate. The treaty ensures no additional US tax burden on top of Austria's domestic rate.

**Without a W-8BEN:**

Dividends would be withheld at 30% ($1,800 instead of $900). Austria credits only the treaty rate (15% = $900), meaning the extra $900 in US withholding is not creditable and must be reclaimed from the IRS separately - a process requiring a Form 1040-NR filing in the US.

---

<!-- ADSENSE / AFFILIATE PLACEHOLDER
     Position: Before FAQ section
     Recommended: Responsive display ad or financial tools affiliate
     Replace this comment block with your AdSense tag or affiliate banner HTML -->

---

## Frequently Asked Questions

**Does the US-Austria treaty apply to ETFs?**
Yes. Dividends from US-listed ETFs (SPY, VTI, QQQ, etc.) are treated as US-source dividends subject to the 15% treaty rate with a valid W-8BEN. ETFs domiciled in Ireland or Luxembourg (UCITS ETFs) are not US-source - they may distribute dividends with different withholding depending on their domicile and the treaties Ireland or Luxembourg have with their own holdings.

**Do I need to file a tax return in Austria for US investment income?**
If your Austrian broker (Inlandsverwahrer) handles your account, KeSt is deducted automatically and you typically do not need to include investment income in your tax return. If you use a foreign broker (Auslandsverwahrer), you must file an E1 return and declare all foreign investment income using Form E1kv.

**What is the Austrian Steuernummer and do I need it for the W-8BEN?**
The Steuernummer is your Austrian tax identification number assigned by the Finanzamt. Include it in your W-8BEN where it asks for a "Foreign tax identifying number." If you do not yet have one, apply at your local Finanzamt. It is required for the W-8BEN to be complete.

**What if a dividend is paid before my W-8BEN reaches the broker?**
Your broker withholds 30%. To recover the excess 15% (the difference between the 30% withheld and the 15% treaty rate), you must file a US non-resident tax return (Form 1040-NR) with the IRS or use a tax reclaim service. The Austrian credit applies only up to the treaty rate - the excess 15% is recoverable only from the US side.

**Are capital gains from selling US stocks taxable in the US?**
No, for portfolio investors holding less than 10% of the company. Under Article 13 of the treaty, gains from securities held as investments are taxable only in Austria. Austrian KeSt of 27.5% applies.

**How does the treaty interact with UCITS ETFs?**
If you invest in US markets through Irish-domiciled UCITS ETFs (e.g., iShares Core S&P 500 UCITS ETF), the US withholding situation is different: the UCITS fund itself receives US dividends with a 15% US withholding (under the US-Ireland treaty) at the fund level, and then distributes dividends to you. Austrian KeSt applies to distributions you receive. The US-Austria treaty does not directly reduce your withholding further because the income passes through an Irish fund. UCITS ETFs can be more tax-efficient for Austrian investors in some situations - specifically when the ETF accumulates (reinvests) dividends rather than distributing them.

**Is the US-Austria treaty currently under renegotiation?**
According to PWC's Austria Tax Summary (2026), the treaty is currently under revision negotiations. Changes could affect withholding rates and provisions in future years. Consult a current source or tax advisor before making significant decisions based on the current treaty rates.

**How does Austria's treaty compare to other major US treaties?**
Austria's 15% portfolio dividend rate and 0% interest rate match the [US-UK treaty](/taxes/us-uk-tax-treaty-investors/) and are more favorable than the [US-Australia treaty](/taxes/us-australia-tax-treaty-investors/)'s 10% interest withholding. It is less favorable than the [US-China treaty](/taxes/us-china-tax-treaty-investors/), which offers a flat 10% dividend rate, but Austria's KESt credit system and Pensionskasse exemption give it structural advantages China's domestic tax treatment does not match. For a similar Central European comparison, the [US-Canada treaty](/taxes/us-canada-tax-treaty-investors-2027/) and its RRSP provisions take a different approach entirely.

---

## Where This Leaves Austrian Investors

The US-Austria tax treaty (1996) is one of the more favorable treaties for investment income:

- **Dividends from US stocks and ETFs:** 15% US withholding (down from 30%) with a valid W-8BEN. Austrian KeSt of 27.5% applies, with the 15% US withholding credited - effective combined rate: 27.5%
- **Interest from US bonds and Treasury instruments:** 0% US withholding. Only Austrian KeSt of 27.5% applies
- **Capital gains from selling US securities:** 0% in the US. Austrian KeSt of 27.5% at filing
- **REIT dividends:** 15% US withholding for retail investors (<10% ownership). Same treatment as regular dividends for individual investors
- **Pensionskasse holdings:** 0% US withholding on dividends received by qualifying Austrian pension funds - a significant advantage for occupational pension savings
- **W-8BEN required:** File this form with your broker to activate treaty rates. Valid for three years, applies based on Austrian tax residency regardless of nationality

The treaty ensures Austrian tax residents pay no more on US investment income than they would on domestic Austrian securities - 27.5% KeSt - with no double taxation.

---

*Everything here about investing from Austria is general, not personal, information. It does not constitute tax or legal advice. Treaty provisions and Austrian domestic tax law are subject to change. Verify current rules with the Austrian Finanzamt or a qualified tax advisor before making investment decisions. The US-Austria treaty text is publicly available at irs.gov/pub/irs-trty/austria.pdf. KESt rate confirmed current for 2026 via finanzinfo.at and onlinebrokertest.at. Information verified as of August 2026.*

For a full side-by-side view across every US treaty country, the [tax map](/resources/tax-map/) tool visualizes all the rates. Austria's 15% portfolio dividend rate matches most Western European treaties including the [US-UK](/taxes/us-uk-tax-treaty-investors/), [US-Germany](/taxes/us-germany-tax-treaty-investors/), and [US-Belgium](/taxes/us-belgium-tax-treaty-investors/) agreements. The 0% interest rate and 0% pension fund rate put it among the more favorable treaties in the network.

## Related Guides

- [W-8BEN Form Complete Guide for International Investors](/taxes/w8ben-form-non-us-investors/)
- [US Dividend Withholding Tax for Foreign Investors](/taxes/taxes-us-dividends-foreign-investors/)
- [PFIC Rules for International Investors](/taxes/pfic-rules-international-investors/)
- [US-UK Tax Treaty for Investors](/taxes/us-uk-tax-treaty-investors/)
- [US-Germany Tax Treaty for Investors](/taxes/us-germany-tax-treaty-investors/)
- [US-Czech Republic Tax Treaty for Investors](/taxes/us-czech-republic-tax-treaty-investors/)
- [Best Brokers for International Investors](/best-brokers/best-brokers-international-investors-2027/)
