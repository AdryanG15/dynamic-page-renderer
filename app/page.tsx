import PageBuilder, { type Section } from "../components/PageBuilder";
import data from "../data/data.json";

export default function Home() {
  return (
    <main className="page">
      <PageBuilder sections={data as Section[]} />
    </main>
  );
}
