import { redirect } from "next/navigation";

/** Public entry: send people into the app shell; middleware handles auth. */
export default function RootPage() {
  redirect("/learn");
}
