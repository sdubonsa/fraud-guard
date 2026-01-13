// MongoDB initialization script
db = db.getSiblingDB('fraudguard');

// Create collections
db.createCollection('transactions');
db.createCollection('decisions');

// Create indexes for transactions
db.transactions.createIndex({ "transaction_id": 1 }, { unique: true });
db.transactions.createIndex({ "timestamp": -1 });
db.transactions.createIndex({ "risk_score": -1 });
db.transactions.createIndex({ "status": 1 });
db.transactions.createIndex({ "user_id": 1 });

// Create indexes for decisions
db.decisions.createIndex({ "transaction_id": 1 });
db.decisions.createIndex({ "analyst_id": 1 });
db.decisions.createIndex({ "timestamp": -1 });

// Create a user for the application
db.createUser({
  user: 'fraudguard_app',
  pwd: 'fraudguard_password',
  roles: [
    {
      role: 'readWrite',
      db: 'fraudguard'
    }
  ]
});

print('MongoDB initialization completed');
