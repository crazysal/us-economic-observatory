import type { Disposition } from "./contracts";
export const reasons: Record<Disposition, string> = {
  allow: "",
  unknown_measure: "No exact measure in this release.",
  unavailable: "This exact observation period is absent.",
  not_reviewed:
    "Research exists, but this value has not been reviewed for publication.",
  blocked: "The value is not cleared for numeric publication.",
  reference_only: "The source is reference-only; numeric output is withheld.",
  withheld: "One or more required fields are not cleared for this comparison.",
  operator_not_enabled:
    "This transformation has not been enabled for the requested period.",
};
