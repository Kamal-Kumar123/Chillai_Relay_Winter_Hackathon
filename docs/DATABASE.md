# Database Design

## DynamoDB Tables

| Table | Partition Key | GSIs |
|-------|--------------|------|
| Users | user_id | - |
| Organisations | organisation_id | - |
| Inventory | inventory_id | organisation_id-index |
| ReliefRequests | request_id | organisation_id-index, status-index |
| AllocationPlans | plan_id | status-index |
| Assignments | assignment_id | volunteer_id-index, status-index, plan_id-index |
| WeatherSnapshots | location_id | - |
| Notifications | notification_id | recipient_id-index |
| AuditEvents | event_id | - |
| IdempotencyRecords | idempotency_id | - |
| ReplanningProposals | proposal_id | - |

## Inventory Invariant

```
total_accepted_quantity = available_quantity + reserved_quantity + dispatched_quantity + delivered_quantity + withdrawn_quantity
```

## Concurrency Control

- Optimistic locking via `version` field
- DynamoDB conditional expressions for updates
- TransactWriteItems for atomic multi-table operations
- Conditional claims for volunteer assignment conflicts
