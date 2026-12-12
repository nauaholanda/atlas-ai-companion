import { CalendarDays, Compass, MapPin, TrainFront, Wallet, type LucideIcon } from "lucide-react";
import { planFields, type Plan, type PlanField } from "./chat-stream";

const fields = [
  { field: "destination", Icon: MapPin },
  { field: "period", Icon: CalendarDays },
  { field: "budget", Icon: Wallet },
  { field: "experiences", Icon: Compass },
  { field: "transport", Icon: TrainFront },
] as const satisfies readonly { field: PlanField; Icon: LucideIcon }[];

const statusLabels = {
  DECIDED: "Decided",
  EXPLORING: "Exploring",
  TBD: "Not decided",
} satisfies Record<Plan[PlanField]["status"], string>;

export default function StayPlan({
  plan,
  isBusy,
  onReset,
}: {
  plan: Plan;
  isBusy: boolean;
  onReset: () => void;
}) {
  const decisionsMade = fields.filter(({ field }) => plan[field].status === "DECIDED").length;

  return (
    <aside className="workspace-plan" aria-labelledby="stay-plan-title">
      <div className="workspace-plan-summary">
        <h2 id="stay-plan-title">Your stay</h2>
        <p aria-live="polite">{decisionsMade} of {fields.length} decisions made</p>
        <progress className="workspace-plan-progress" aria-label="Stay decisions made" value={decisionsMade} max={fields.length} />
      </div>
      <dl className="workspace-plan-fields">
        {fields.map(({ field, Icon }) => {
          const { status, value } = plan[field];
          return (
            <div className="workspace-plan-field" key={field}>
              <dt>
                <Icon aria-hidden="true" />
                <span>{planFields[field]}</span>
              </dt>
              <dd>
                <span className="workspace-plan-field-status" data-status={status}>{statusLabels[status]}</span>
                {status !== "TBD" && value && <span className="workspace-plan-field-value">{value}</span>}
              </dd>
            </div>
          );
        })}
      </dl>
      <button className="workspace-button workspace-reset" type="button" disabled={isBusy} onClick={onReset}>
        Plan another stay
      </button>
    </aside>
  );
}
