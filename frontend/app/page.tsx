export default function Page() {
  return (
    <main className="flex items-center justify-center h-screen">
      <div className="text-center space-y-4">
        <h1 className="text-3xl font-bold">ITS-aware JEE Chemistry Quiz</h1>
        <p className="text-gray-600">Sign up or log in to get started.</p>
        <div className="space-x-3">
          <a className="px-4 py-2 rounded bg-blue-600 text-white" href="/auth/login">Login</a>
          <a className="px-4 py-2 rounded bg-gray-800 text-white" href="/auth/signup">Sign up</a>
        </div>
      </div>
    </main>
  )
}


