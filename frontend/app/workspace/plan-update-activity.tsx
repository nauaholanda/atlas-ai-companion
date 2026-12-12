import { ChevronUp, Pencil } from "lucide-react";
import type { MouseEvent } from "react";
import type { Plan } from "./chat-stream";
import PlanFieldList from "./plan-field-list";

export default function PlanUpdateActivity({ changes, onToggle }: { changes: Partial<Plan>; onToggle: () => void }) {
  function toggle(event: MouseEvent<HTMLElement>) {
    const details = event.currentTarget.closest("details");
    if (!details) return;

    event.preventDefault();
    details.open = !details.open;
    onToggle();
  }

  return (
    <details className="workspace-message workspace-plan-update">
      <summary onClick={toggle}>
        <Pencil aria-hidden="true" />
        <span>Stay plan updated</span>
        <ChevronUp className="workspace-plan-update-chevron" aria-hidden="true" />
      </summary>
      <PlanFieldList className="workspace-plan-update-fields" plan={changes} />
    </details>
  );
}
