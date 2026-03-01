# Company ERP Coding Standards

## 1. PHP Standards
- Always use PDO for database connections.
- Use `try-catch` blocks for all database operations.
- Controllers should follow the naming convention `[Feature]Controller.php`.
- Use associative arrays for data passing to views.

## 2. HTML/Frontend Standards
- Use Bootstrap 5 for all forms.
- All input fields must have a corresponding `<label>`.
- Use the class `erp-form-container` for the main form wrapper.

## 3. Database Standards
- Tables must use `InnoDB` engine.
- Every table must have `id` (Primary Key), `created_at`, and `updated_at`.
- Use snake_case for column names.

## 4. JS Standards
- Use `fetch` for AJAX calls.
- All forms must have client-side validation before submission.
