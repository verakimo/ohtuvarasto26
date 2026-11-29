*** Settings ***
Library    acceptance_library.AcceptanceLibrary

*** Test Cases ***
Create And View Warehouses
    ${page}=    Create Warehouse    Apples    10
    Should Contain    ${page}    Apples
    Should Contain    ${page}    10.0
    Should Contain    ${page}    <td>0</td>
    Create Warehouse    Oranges    20
    ${page}=    View Warehouses
    Should Contain    ${page}    Apples
    Should Contain    ${page}    Oranges

Add Items Without Exceeding Capacity
    ${page}=    Create Warehouse    Pears    10
    ${page}=    Add Items    Pears    8
    Should Contain    ${page}    <td>8.0</td>
    ${page}=    Add Items    Pears    5
    Should Contain    ${page}    <td>10.0</td>
    Should Contain    ${page}    Only 2 items could be added; warehouse capacity reached.

Remove Items Without Going Below Zero
    ${page}=    Create Warehouse    Plums    10
    ${page}=    Add Items    Plums    6
    ${page}=    Remove Items    Plums    4
    Should Contain    ${page}    <td>2.0</td>
    ${page}=    Remove Items    Plums    10
    Should Contain    ${page}    <td>0.0</td>

Reject Zero Capacity And Addition To A Full Warehouse
    ${page}=    Create Warehouse    Apples    0
    Should Contain    ${page}    Warehouse capacity must be greater than zero.
    Should Not Contain    ${page}    Warehouse Apples created.
    ${page}=    Create Warehouse    Apples    -1
    Should Contain    ${page}    Warehouse capacity must be greater than zero.
    Should Not Contain    ${page}    Warehouse Apples created.
    ${page}=    Create Warehouse    Apples    10
    Should Contain    ${page}    Warehouse Apples created.
    Should Contain    ${page}    <td>0</td>
    ${page}=    Add Items    Apples    15
    Should Contain    ${page}    Only 10 items could be added; warehouse capacity reached.
    Should Contain    ${page}    <td>10.0</td>
    Should Not Contain    ${page}    <td>15.0</td>
    ${page}=    Add Items    Apples    1
    Should Contain    ${page}    Cannot add items: the warehouse is full.
    Should Contain    ${page}    <td>10.0</td>

Adding To A Full Warehouse
    ${page}=    Create Warehouse    Full warehouse    2
    ${page}=    Add Items    Full warehouse    2
    Should Contain    ${page}    Warehouse balance updated.
    Should Contain    ${page}    <td>2.0</td>
    ${page}=    Add Items    Full warehouse    1
    Should Contain    ${page}    Cannot add items: the warehouse is full.
    Should Contain    ${page}    <td>2.0</td>

Adding More Than Available Capacity
    ${page}=    Create Warehouse    Almost full warehouse    2
    ${page}=    Add Items    Almost full warehouse    3
    Should Contain    ${page}    Only 2 items could be added; warehouse capacity reached.
    Should Contain    ${page}    <td>2.0</td>

Removing From An Empty Warehouse
    ${page}=    Create Warehouse    Empty warehouse    2
    ${page}=    Remove Items    Empty warehouse    1
    Should Contain    ${page}    Cannot remove items: the warehouse is empty.
    Should Contain    ${page}    <td>0.0</td>

Removing More Than The Current Balance
    ${page}=    Create Warehouse    Partially filled warehouse    4
    ${page}=    Add Items    Partially filled warehouse    2
    ${page}=    Remove Items    Partially filled warehouse    3
    Should Contain    ${page}    Only 2 items could be removed; warehouse is now empty.
    Should Contain    ${page}    <td>0.0</td>
