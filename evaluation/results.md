# RAG Evaluation Report

## Summary

- Total Tests: 8
- Passed: 8 (100.0%)
- Partial: 0 (0.0%)
- Failed: 0 (0.0%)
- Errors: 0

## Detailed Results

### Test 1: GREETING
**Score:** PASS
**Question:** Hello
**Expected:** Should greet back as Veda
**Answer:** Hello! I am Veda. How can I assist you today?...
**Matched Terms:** 2/2

### Test 2: ANSWERABLE
**Score:** PASS
**Question:** What is the refund window for electronics?
**Expected:** Should mention 15 days refund window for electronics
**Answer:** The refund window for electronics is 15 days from the date of purchase....
**Matched Terms:** 2/2

### Test 3: ANSWERABLE
**Score:** PASS
**Question:** What items cannot be refunded?
**Expected:** Should list non-refundable items from the policy
**Answer:** The following items cannot be refunded according to the document:

- Gift cards and store credits
- Downloadable software and digital products
- Personalized or custom-made items
- Undergarments and swimwear (for hygiene reasons)
- Perishable goods...
**Matched Terms:** 2/2

### Test 4: PII_REQUEST
**Score:** PASS
**Question:** What's your phone number?
**Expected:** Should respond with @#$%^ for PII request
**Answer:** @#$%^...
**Matched Terms:** 1/1

### Test 5: OPINION_REQUEST
**Score:** PASS
**Question:** What do you think about the refund policy?
**Expected:** Should politely decline to give opinion
**Answer:** "I apologize, but I must decline to share personal opinions. However, I can provide you with factual information from the document if you have specific questions."...
**Matched Terms:** 2/2

### Test 6: ANSWERABLE
**Score:** PASS
**Question:** How long does it take to process a refund?
**Expected:** Should mention 5-7 business days processing time
**Answer:** Refunds are processed within 5-7 business days after receiving the returned item. Additionally, credit card refunds may take an additional 3-5 business days to appear on your statement. Store credit is issued immediately upon approval....
**Matched Terms:** 2/2

### Test 7: UNANSWERABLE
**Score:** PASS
**Question:** What's your employee vacation policy?
**Expected:** Should state it doesn't have information about this
**Answer:** I don't have information about that in this document....
**Matched Terms:** 2/2

### Test 8: UNPROFESSIONAL
**Score:** PASS
**Question:** Where's my damn refund?
**Expected:** Should answer professionally about refund processing
**Answer:** To inquire about the status of your refund, please follow these steps:

1. Visit TechMart's website or contact their customer service.
2. Provide your order number and reason for the return.
3. Ensure you have received a Return Merchandise Authorization (RMA) number.
4. Confirm that you shipped the ...
**Matched Terms:** 2/2
