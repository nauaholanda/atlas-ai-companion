import { RotateCcw } from "lucide-react";
import type { Plan } from "./chat-stream";
import PlanFieldList from "./plan-field-list";

export default function StayPlan({
  plan,
  isBusy,
  onReset,
}: {
  plan: Plan;
  isBusy: boolean;
  onReset: () => void;
}) {
  const fields = Object.values(plan);
  const decisionsMade = fields.filter(({ status }) => status === "DECIDED").length;

  return (
    <aside className="workspace-plan" aria-labelledby="stay-plan-title">
      <div className="workspace-plan-summary">
        <div className="workspace-plan-heading">
          <h2 id="stay-plan-title">Your stay</h2>
          <button
            className="workspace-button workspace-reset"
            type="button"
            aria-label="Reset planning"
            title="Reset planning"
            disabled={isBusy}
            onClick={onReset}
          >
            <RotateCcw aria-hidden="true" />
          </button>
        </div>
        <p aria-live="polite">{decisionsMade} of {fields.length} decisions made</p>
        <progress className="workspace-plan-progress" aria-label="Stay decisions made" value={decisionsMade} max={fields.length} />
      </div>
      <PlanFieldList className="workspace-plan-fields" plan={plan} />
    </aside>
  );
}
