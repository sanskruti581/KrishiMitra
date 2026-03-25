'use client'

export default function FarmerDashboard() {
  return (
    <div className="space-y-6">
      <div>
        <h2 className="text-3xl font-bold text-gray-900">Welcome, Farmer!</h2>
        <p className="text-gray-600 mt-2">Manage your crops, track prices, and get AI insights</p>
      </div>

      <div className="grid grid-cols-1 md:grid-cols-4 gap-4">
        {/* Quick Stats */}
        <div className="bg-white p-6 rounded-lg shadow">
          <h3 className="text-gray-500 text-sm font-medium">Active Listings</h3>
          <p className="text-3xl font-bold text-green-600 mt-2">0</p>
        </div>

        <div className="bg-white p-6 rounded-lg shadow">
          <h3 className="text-gray-500 text-sm font-medium">Pending Orders</h3>
          <p className="text-3xl font-bold text-blue-600 mt-2">0</p>
        </div>

        <div className="bg-white p-6 rounded-lg shadow">
          <h3 className="text-gray-500 text-sm font-medium">Total Earnings</h3>
          <p className="text-3xl font-bold text-green-600 mt-2">₹0</p>
        </div>

        <div className="bg-white p-6 rounded-lg shadow">
          <h3 className="text-gray-500 text-sm font-medium">Rating</h3>
          <p className="text-3xl font-bold text-yellow-600 mt-2">—</p>
        </div>
      </div>

      {/* Features */}
      <div className="grid grid-cols-1 md:grid-cols-2 gap-6 mt-8">
        <div className="bg-green-50 p-6 rounded-lg border-l-4 border-green-600">
          <h3 className="text-lg font-semibold text-green-900 mb-2">Create New Listing</h3>
          <p className="text-green-700">Post your crops on the marketplace and connect with buyers</p>
        </div>

        <div className="bg-blue-50 p-6 rounded-lg border-l-4 border-blue-600">
          <h3 className="text-lg font-semibold text-blue-900 mb-2">Market Intelligence</h3>
          <p className="text-blue-700">View real-time prices and AI predictions for best selling time</p>
        </div>

        <div className="bg-purple-50 p-6 rounded-lg border-l-4 border-purple-600">
          <h3 className="text-lg font-semibold text-purple-900 mb-2">AI Chat Assistant</h3>
          <p className="text-purple-700">Get personalized advice from our Grok AI assistant</p>
        </div>

        <div className="bg-orange-50 p-6 rounded-lg border-l-4 border-orange-600">
          <h3 className="text-lg font-semibold text-orange-900 mb-2">Nearby Markets</h3>
          <p className="text-orange-700">Find nearby mandis with real-time navigation</p>
        </div>
      </div>
    </div>
  )
}
