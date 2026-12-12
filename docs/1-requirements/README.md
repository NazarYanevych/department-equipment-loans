# Lab 1 — Requirements

## Use case diagram

![Use case diagram](use-case-diagram.svg)

Source: [use-case-diagram.puml](use-case-diagram.puml)

| Actor | Kind | What they want from the system |
|---|---|---|
| **Student** | primary, a person | find available equipment and borrow it |
| **Lab Assistant** | primary, a person | review loan requests and record returns |
| **E-mail Service** | supporting, an external system | the system uses it to send notifications |

## Use case specification: UC2 Request Loan

| Field | Content |
|---|---|
| **Primary actor** | Student |
| **Level** | user goal |
| **Precondition** | The student is signed in. |
| **Success guarantee** | A loan with the status *Requested* is stored for this student and this equipment item. A notification for the lab assistant is stored and will be sent. |

**Main success scenario**

1. Student chooses an equipment item from the list of available equipment.
2. System shows the item's description, category and available quantity.
3. Student enters a purpose and loan period, and submits the loan request.
4. System checks that the student has no active loan for this item and that the item has at least one available unit.
5. System stores the loan with the status *Requested*.
6. System notifies the lab assistant by e-mail.
7. System shows the student the loan and its status.

**Extensions**

- **4a.** The student already has an active loan (*Requested* or *Approved*) for this equipment item:
  System refuses the new request and shows the existing loan. The use case ends.
- **4b.** The equipment item has no available units left:
  System informs the student that the item is currently unavailable. The use case continues at step 1.
- **6a.** The e-mail cannot be sent now:
  System keeps the loan request and sends the e-mail later. The use case continues at step 7.

**Words used above.** *Available equipment* — an equipment item with at least one available unit. *Available quantity* — the item's total quantity minus its *Approved* loans. *Active loan* — a loan that is *Requested* or *Approved*.
