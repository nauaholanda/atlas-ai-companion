import Link from "next/link";

export default function Home() {
  return (
    <div className="m-auto flex w-full max-w-2xl flex-col items-center py-8 text-center">
      <h1 className="text-2xl font-normal text-balance sm:text-3xl">
        A different place.{" "}
        <span className="text-[color:color-mix(in_srgb,var(--accent)_80%,var(--foreground))]">
          A different pace.
        </span>
      </h1>
      <p className="mt-2 text-base text-foreground/80">
        Discover places that feel like somewhere you belong.
        <br />
        Get ready to experience them.
      </p>
      <Link
        href="/workspace"
        className="mt-4 inline-flex min-h-11 w-full max-w-xs items-center justify-center rounded-lg bg-primary px-4 py-2 font-medium text-primary-foreground hover:bg-primary/90 active:bg-primary/80 focus-visible:outline-2 focus-visible:outline-offset-4 focus-visible:outline-primary"
      >
        Plan your next stay
      </Link>
    </div>
  );
}
