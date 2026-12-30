// Negative costs in the consolidated accounts become positive outflows here.
export function scenario(
  accounts: Record<string, number>,
  customerDays: number,
  inventoryDays: number,
  supplierDays: number,
) {
  const eff = (customerDays * accounts.ca) / 365;
  const inv = (inventoryDays * -accounts.achats) / 365;
  const pay = (supplierDays * -accounts.achats) / 365;
  return { eff, inv, pay, impact: eff + inv + pay };
}
// A smaller expense is a positive contribution, even with a negative base.
export const delta = (value: number, base: number) =>
  base ? ((value - base) / Math.abs(base)) * 100 : NaN;
