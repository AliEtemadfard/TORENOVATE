export const clientConfirmation = "(Client confirmation required)";

export const trustSignals = [
  { title: "Technical background", description: "Civil and structural engineering education or background has been identified by the client; exact credentials and wording are pending verification." },
  { title: "General liability insurance", description: "Coverage status, insurer, policy scope, and any coverage amount must be confirmed before publication." },
  { title: "WSIB status", description: "Applicable coverage or clearance wording and supporting details must be supplied and approved by the client." },
  { title: "Completed projects", description: "Real TORENOVATE project photography and approved project descriptions are required before launch." },
];

export const warrantyCopy = {
  title: "2–3 Year Workmanship Warranty",
  description: "Warranty coverage depends on the project scope and the terms of the agreement.",
};

export const reviewProfiles = {
  googleReviews: "https://www.google.com/maps/place/TORENOVATE/@43.8036533,-79.5686279,11z/data=!4m6!3m5!1s0x882b2dd104e53f0d:0x1177fcd64ed12026!8m2!3d43.8018867!4d-79.417291!16s%2Fg%2F11mrd65gl0!5m1!1e4?entry=ttu",
  homeStars: "https://www.homestars.com/profile/2981333-torenovate",
};

export const verifiedReviews = [
  {
    reviewer: "fouzia Ait, Oshawa",
    rating: 5,
    date: "30 Dec 2025",
    source: "HomeStars",
    href: reviewProfiles.homeStars,
    text: "Very professional and dedicated worker not leaving everyday till the job is done they take every step required to get the work done despite the fact of having some hurdles that could prevent the job to be completed Hadi and Reza have been great my husband and i appreciate their hard work and the attention to the details while working we do appreciate them also for considering and not ignoring cleaning the job site daily",
  },
  {
    reviewer: "HomeStars user from North York",
    rating: 5,
    date: "25 Dec 2025",
    source: "HomeStars",
    href: reviewProfiles.homeStars,
    text: "I hired Torenovate to fully remodel one of the bathrooms in my condo. The job included replacing the tub with a walk in shower, replacing the bathroom fixtures, and re-doing the tiles. Hadi was very helpful and thorough throughout the process. One thing I really appreciate about Hadi was his patience to help me with many first-time questions. He was also very accommodative to my schedules. I liked the quality of his work and would recommend Torenovate to family and friends.",
  },
] as const;
