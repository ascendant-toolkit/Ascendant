// What a Teacher Pro purchase grants. paddle_prices.product is null for the all-courses plan; for the single-subject
// plan it holds that subject's IGCSE course id, and the licence covers the subject at both levels.
export const ALL_COURSES = ["ig-econ", "ig-cs", "a-econ", "a-cs"];

export type Licence = { products: string[]; seats: number };

export function licenceFor(product: string | null): Licence {
  if (!product) return { products: ALL_COURSES, seats: 60 };
  const subject = product.replace(/^(ig|a)-/, "");
  return { products: ALL_COURSES.filter((c) => c.endsWith(`-${subject}`)), seats: 30 };
}

// A purchase on an existing licence. While it is still live nothing is ever taken away (a renewal, an upgrade, or a
// second subject only adds); once it has ended, the new purchase replaces it.
export function mergeLicence(current: Licence, bought: Licence, live: boolean): Licence {
  if (!live) return bought;
  return {
    products: ALL_COURSES.filter((c) => current.products.includes(c) || bought.products.includes(c)),
    seats: Math.max(current.seats, bought.seats),
  };
}
