import { useParams } from "react-router-dom";

import { ResourceDetailPage } from "./ResourceDetailPage";

interface Props {
  title: string;
  path: (id: string) => string;
}

export function ResourceDetailRoute({ title, path }: Props) {
  const { id = "" } = useParams();
  return <ResourceDetailPage title={title} endpoint={path} id={id} />;
}
