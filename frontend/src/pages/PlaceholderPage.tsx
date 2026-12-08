interface Props {
  title: string;
  phase: string;
}

export function PlaceholderPage({ title, phase }: Props) {
  return (
    <section>
      <h1 className="text-2xl font-semibold">{title}</h1>
      <p className="mt-2 text-sm text-stone-500">
        Planned for {phase}. Not implemented yet — no placeholder data is shown.
      </p>
    </section>
  );
}


