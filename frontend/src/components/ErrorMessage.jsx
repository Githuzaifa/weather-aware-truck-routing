function ErrorMessage({ message }) {
  return (
    <div role="alert" className="rounded-xl border border-red-200 bg-red-50 p-4 text-sm text-red-700">
      <p className="font-medium">Couldn't load your routes</p>
      <p className="mt-1">{message}</p>
    </div>
  )
}

export default ErrorMessage
