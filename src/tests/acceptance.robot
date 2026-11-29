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

Remove Items Without Going Below Zero
    ${page}=    Create Warehouse    Plums    10
    ${page}=    Add Items    Plums    6
    ${page}=    Remove Items    Plums    4
    Should Contain    ${page}    <td>2.0</td>
    ${page}=    Remove Items    Plums    10
    Should Contain    ${page}    <td>0.0</td>
