// Every feature module registers here. A module is only shown when its feature flag is on for the site.
export type ModuleId =
  | "annotation"
  | "cmr"
  | "dtp"
  | "interactions"
  | "pharmacovigilance"
  | "messaging"
  | "analytics"
  | "assistant";

export interface ModuleDefinition {
  id: ModuleId;
  title: string;
  stage: number;          // build stage in docs/ROADMAP.md
  offline: boolean;       // must work without network
  roles: string[];        // roles that can see it
}

export const modules: ModuleDefinition[] = [
  { id: "annotation", title: "DTP annotation (research)", stage: 1, offline: true, roles: ["annotator", "adjudicator"] },
  { id: "cmr", title: "Medication review", stage: 2, offline: true, roles: ["pharmacist"] },
  { id: "dtp", title: "Drug therapy problems", stage: 2, offline: true, roles: ["pharmacist"] },
  { id: "interactions", title: "Interaction checker", stage: 3, offline: true, roles: ["pharmacist", "prescriber"] },
  { id: "pharmacovigilance", title: "e-Yellow Form", stage: 4, offline: true, roles: ["pharmacist", "npc_liaison"] },
  { id: "messaging", title: "Messages and follow-up", stage: 5, offline: true, roles: ["pharmacist", "prescriber"] },
  { id: "analytics", title: "Dashboard", stage: 5, offline: false, roles: ["pharmacist", "site_admin", "researcher"] },
  { id: "assistant", title: "Clinical assistant", stage: 6, offline: false, roles: ["pharmacist", "prescriber"] },
];
