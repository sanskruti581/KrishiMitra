'use client'

export default function BuyerDashboard() {
  return (
    <div className="space-y-6">
      <div>
        <h2 className="text-3xl font-bold text-gray-900">Welcome, Buyer!</h2>
        <p className="text-gray-600 mt-2">Browse listings and negotiate directly with farmers</p>
      </div>

      <div className="grid grid-cols-1 md:grid-cols-4 gap-4">
        {/* Quick Stats */}
        <div className="bg-white p-6 rounded-lg shadow">
          <h3 className="text-gray-500 text-sm font-medium">Saved Listings</h3>
          <p className="text-3xl font-bold text-green-600 mt-2">0</p>
        </div>

        <div className="bg-white p-6 rounded-lg shadow">
          <h3 className="text-gray-500 text-sm font-medium">Active Orders</h3>
          <p className="text-3xl font-bold text-blue-600 mt-2">0</p>
        </div>

        <div className="bg-white p-6 rounded-lg shadow">
          <h3 className="text-gray-500 text-sm font-medium">Total Spent</h3>
          <p className="text-3xl font-bold text-green-600 mt-2">₹0</p>
        </div>

        <div className="bg-white p-6 rounded-lg shadow">
          <h3 className="text-gray-500 text-sm font-medium">Messages</h3>
          <p className="text-3xl font-bold text-yellow-600 mt-2">0</p>
        </div>
      </div>

      {/* Features */}
      <div className="grid grid-cols-1 md:grid-cols-2 gap-6 mt-8">
        <div className="bg-green-50 p-6 rounded-lg border-l-4 border-green-600">
          <h3 className="text-lg font-semibold text-green-900 mb-2">Browse Listings</h3>
          <p className="text-green-700">Search and filter fresh crops from farmers near you</p>
        </div>

        <div className="bg-blue-50 p-6 rounded-lg border-l-4 border-blue-600">
          <h3 className="text-lg font-semibold text-blue-900 mb-2">Negotiate</h3>
          <p className="text-blue-700">Chat directly with farmers to discuss prices and delivery</p>
        </div>

        <div className="bg-purple-50 p-6 rounded-lg border-l-4 border-purple-600">
          <h3 className="text-lg font-semibold text-purple-900 mb-2">Secure Payments</h3>
          <p className="text-purple-700">Pay safely through Razorpay with buyer protection</p>
        </div>

        <div className="bg-orange-50 p-6 rounded-lg border-l-4 border-orange-600">
          <h3 className="text-lg font-semibold text-orange-900 mb-2">Track Orders</h3>
          <p className="text-orange-700">Monitor your orders and connect with farmers in real-time</p>
        </div>
      </div>
    </div>
  )
}
