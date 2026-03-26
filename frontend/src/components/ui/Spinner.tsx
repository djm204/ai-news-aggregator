export function Spinner() {
  return (
    <div className="loading" role="status">
      <div className="spinner" />
      <span className="sr-only">Loading articles...</span>
    </div>
  )
}
