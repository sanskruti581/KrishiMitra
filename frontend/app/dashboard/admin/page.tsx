'use client'

export default function AdminDashboard() {
  return (
    <div className="space-y-6">
      <div>
        <h2 className="text-3xl font-bold text-gray-900">Admin Dashboard</h2>
        <p className="text-gray-600 mt-2">Manage users, listings, prices, and system health</p>
      </div>

      <div className="grid grid-cols-1 md:grid-cols-4 gap-4">
        {/* Quick Stats */}
        <div className="bg-white p-6 rounded-lg shadow">
          <h3 className="text-gray-500 text-sm font-medium">Total Users</h3>
          <p className="text-3xl font-bold text-green-600 mt-2">0</p>
        </div>

        <div className="bg-white p-6 rounded-lg shadow">
          <h3 className="text-gray-500 text-sm font-medium">Active Listings</h3>
          <p className="text-3xl font-bold text-blue-600 mt-2">0</p>
        </div>

        <div className="bg-white p-6 rounded-lg shadow">
          <h3 className="text-gray-500 text-sm font-medium">Total Revenue</h3>
          <p className="text-3xl font-bold text-green-600 mt-2">₹0</p>
        </div>

        <div className="bg-white p-6 rounded-lg shadow">
          <h3 className="text-gray-500 text-sm font-medium">System Status</h3>
          <p className="text-3xl font-bold text-green-600 mt-2">Healthy</p>
        </div>
      </div>

      {/* Admin Features */}
      <div className="grid grid-cols-1 md:grid-cols-2 gap-6 mt-8">
        <div className="bg-purple-50 p-6 rounded-lg border-l-4 border-purple-600">
          <h3 className="text-lg font-semibold text-purple-900 mb-2">User Management</h3>
          <p className="text-purple-700">Manage users, roles, and permissions</p>
        </div>

        <div className="bg-blue-50 p-6 rounded-lg border-l-4 border-blue-600">
          <h3 className="text-lg font-semibold text-blue-900 mb-2">Listings Moderation</h3>
          <p className="text-blue-700">Review, approve, or reject user listings</p>
        </div>

        <div className="bg-green-50 p-6 rounded-lg border-l-4 border-green-600">
          <h3 className="text-lg font-semibold text-green-900 mb-2">Price Ingestion</h3>
          <p className="text-green-700">Manage market price data and predictions</p>
        </div>

        <div className="bg-orange-50 p-6 rounded-lg border-l-4 border-orange-600">
          <h3 className="text-lg font-semibold text-orange-900 mb-2">Analytics</h3>
          <p className="text-orange-700">View platform metrics and user activity insights</p>
        </div>
      </div>
    </div>
  )
}
