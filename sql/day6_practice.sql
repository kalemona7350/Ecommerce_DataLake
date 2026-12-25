-- Exercise 1: Display all products.
select * from products;

--Exercise 2: Find products with a price greater than 1600.
select * from products where price > 1600;

--Exercise 3: Display orders with status Completed.
select * from orders where status='Completed';

--Exercise 4: Calculate the number of orders.
select count(*) As total_orders from orders

--Exercise 5: Display each customer's name and their order amount using a JOIN.
select c.customer_name, 
o.order_id,
o.amount
from customers c
INNER JOIN orders o
ON c.tenant_id=o.tenant_id
AND c.customer_id=o.customer_id;

--Exercise 6: Calculate total sales for each customer.

select 
c.customer_name,
sum(o.amount) As total_sales
 from customers c
 INNER JOIN orders o 
 ON c.tenant_id=o.tenant_id
AND c.customer_id=o.customer_id
GROUP BY 
c.tenant_id,
    c.customer_id,
    c.customer_name;

