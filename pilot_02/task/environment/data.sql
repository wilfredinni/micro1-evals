INSERT INTO accounts (id, name, status) VALUES
    (10, 'Blue Lake', 'active'),
    (20, 'South River', 'paused');
INSERT INTO invoices (id, account_id, reference, total_cents) VALUES
    (101, 10, 'F-001', 12500),
    (102, 10, 'F-002', 0),
    (103, 20, 'F-003', 98765);
