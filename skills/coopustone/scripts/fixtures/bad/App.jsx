export function App({ isLoading }) {
  return (
    <div>
      {isLoading && <Spinner />}
      <button className="h-8 w-8 duration-500 ease-linear uppercase">OK</button>
    </div>
  );
}
export function Modal2() { return <div className="fixed inset-0 bg-black/50" />; }
