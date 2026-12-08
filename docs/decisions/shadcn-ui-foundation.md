# shadcn/ui foundation for Atlas

Atlas uses shadcn/ui with the Radix Nova preset to add shared UI components to the existing Next.js app. The CLI configures registry paths and places component source in the frontend as features need it. Radix provides the primitive APIs for those components. Base UI was also an option and would generate components with different APIs.

Use Tailwind CSS v4 through the Turbopack loader supported by the installed Next.js version. Keep Atlas's palette in the global stylesheet as semantic CSS variables so application code and generated components can use the same colors. The frontend owns the generated source and will review registry updates alongside its local changes.
