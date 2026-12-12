import { planFields, type Plan, type PlanField } from "./chat-stream";

const categories = [
  { status: "DECIDED", title: "Decided" },
  { status: "EXPLORING", title: "Exploring" },
  { status: "TBD", title: "To be decided" },
] as const;

const fields = Object.keys(planFields) as PlanField[];

function joinFieldNames(names: string[]) {
  if (names.length < 2) return names[0];
  return `${names.slice(0, -1).join(", ")} and ${names.at(-1)}`;
}

export default function StayPlan({
  plan,
  isBusy,
  onReset,
}: {
  plan: Plan;
  isBusy: boolean;
  onReset: () => void;
}) {
  return (
    <aside className="workspace-plan" aria-labelledby="stay-plan-title">
      <h2 id="stay-plan-title">Your stay <span className="workspace-highlight">plan</span></h2>
      <div className="workspace-plan-groups">
        {categories.map(({ status, title }) => {
          const matchingFields = fields.filter((field) => plan[field].status === status);
          return (
            <section key={status}>
              <h3 data-status={status}>{title}: {matchingFields.length}/{fields.length}</h3>
              {status === "TBD" ? (
                <p>{joinFieldNames(matchingFields.map((field) => planFields[field]))}</p>
              ) : (
                <dl>
                  {matchingFields.map((field) => (
                    <div key={field}>
                      <dt>{planFields[field]}: </dt>
                      <dd>{plan[field].value}</dd>
                    </div>
                  ))}
                </dl>
              )}
            </section>
          );
        })}
      </div>
      <button className="workspace-button workspace-reset" type="button" disabled={isBusy} onClick={onReset}>
        Plan another stay
      </button>
    </aside>
  );
}
