export type ProcessStep = {
  title: string;
  summary: string;
  detail: string;
};

export const projectProcess: ProcessStep[] = [
  { title: "Site Visit & Consultation", summary: "Discuss goals, existing conditions, scope, and expectations.", detail: "Begin with a conversation and site review focused on the property, the work being considered, priorities, and the information needed to define the next step." },
  { title: "Estimate", summary: "Prepare and explain an estimate based on the discussed scope.", detail: "Develop an estimate around the understood project scope and review the assumptions, allowances, and open decisions that may affect it." },
  { title: "Contract", summary: "Document the agreed scope, responsibilities, and project terms.", detail: "Record the agreed work, responsibilities, payment structure, and project conditions before construction begins." },
  { title: "Construction", summary: "Coordinate work, specialist trades, and project progress.", detail: "Sequence construction activities and coordinate specialist subcontractors where required while keeping the project scope and progress visible." },
  { title: "Handover", summary: "Review the completed work and discuss outstanding items.", detail: "Walk through the completed scope, identify any outstanding items, and review the transition from construction to project completion." },
  { title: "Warranty & Support", summary: "Confirm applicable workmanship coverage and post-project communication.", detail: "Review the workmanship warranty terms that apply to the specific project scope and explain how post-project questions or concerns should be communicated." },
];
