import { CalendarDays, Compass, MapPin, TrainFront, Wallet, type LucideIcon } from "lucide-react";
import { planFields, type Plan, type PlanField } from "./chat-stream";

const fieldIcons = {
  destination: MapPin,
  period: CalendarDays,
  budget: Wallet,
  experiences: Compass,
  transport: TrainFront,
} satisfies Record<PlanField, LucideIcon>;

const fields = Object.keys(fieldIcons) as PlanField[];
const statusLabels = {
  DECIDED: "Decided",
  EXPLORING: "Exploring",
  TBD: "Not decided",
} satisfies Record<Plan[PlanField]["status"], string>;

export default function PlanFieldList({ plan, className }: { plan: Partial<Plan>; className: string }) {
  return (
    <dl className={className}>
      {fields.map((field) => {
        const entry = plan[field];
        if (!entry) return null;

        const { status, value } = entry;
        const Icon = fieldIcons[field];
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
  );
}
