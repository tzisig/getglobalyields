/** Articles in the Best Brokers section; URLs are /best-brokers/{slug} */

export type HubGuideEntry = {
  slug: string;
  title: string;
  kind: 'guide';
  contentId: string;
};

export type HubReviewEntry = {
  slug: string;
  title: string;
  kind: 'review';
  contentId: string;
};

export type HubComingEntry = {
  slug: string;
  title: string;
  kind: 'coming';
  teaser?: string;
};

export type BestBrokersHubEntry = HubGuideEntry | HubReviewEntry | HubComingEntry;

export const BEST_BROKERS_HUB: BestBrokersHubEntry[] = [
  {
    slug: 'how-to-open-a-us-brokerage-account-as-a-non-resident-2027-guide',
    title: 'How to Open a US Brokerage Account as a Non-Resident',
    kind: 'guide',
    contentId: 'how-to-open-a-us-brokerage-account-as-a-non-resident-2027-guide',
  },
  {
    slug: 'best-brokers-international-investors-2027',
    title: 'Best Brokers for International Investors in 2027',
    kind: 'guide',
    contentId: 'best-brokers-international-investors-2027',
  },
  {
    slug: 'interactive-brokers-review-2027-the-best-broker-for-international-investors',
    title: 'Interactive Brokers Review 2027',
    kind: 'review',
    contentId: 'interactive-brokers-review-2027-the-best-broker-for-international-investors',
  },
  {
    slug: 'etoro-review-2027',
    title: 'eToro Review 2027',
    kind: 'review',
    contentId: 'etoro-review-2027',
  },
  {
    slug: 'saxo-bank-review-2027',
    title: 'Saxo Bank Review 2027',
    kind: 'review',
    contentId: 'saxo-bank-review-2027',
  },
  {
    slug: 'interactive-brokers-vs-ibkr-lite-for-non-us-investors',
    title: 'Interactive Brokers vs IBKR Lite for Non-US Investors',
    kind: 'coming',
    teaser: 'A focused comparison of Pro vs Lite for international account holders.',
  },
  {
    slug: 'tastytrade-review-2027',
    title: 'tastytrade Review 2027',
    kind: 'coming',
    teaser: 'An options-first broker with strong platform UX. International availability depends on residency.',
  },
  {
    slug: 'firstrade-review-2027',
    title: 'Firstrade Review 2027',
    kind: 'coming',
    teaser: 'Zero-commission US broker for many non-US nationals - fees, platform, and what to watch for.',
  },
];
