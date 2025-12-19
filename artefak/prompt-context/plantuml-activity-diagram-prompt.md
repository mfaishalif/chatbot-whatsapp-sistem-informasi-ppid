# Context: PlantUML Activity Diagram (Beta Syntax)

Use this syntax guide to generate Activity Diagrams.

## Basic Structure
- **Start/End**: Use `start`, `stop`, or `end`.
- **Action**: `:Action Name;` (Ends with semicolon).
- **Text Formatting**: `**Bold**`, `//Italics//`, `__Underline__`.

## Control Flow
### Conditionals
```plantuml
if (Condition?) then (yes)
  :Action 1;
else (no)
  :Action 2;
endif
```
**Else-If:**
```plantuml
if (A) then (yes)
  :Do A;
elseif (B) then (yes)
  :Do B;
else (nothing)
  :Do Else;
endif
```

### Loops
**Repeat Loop (Do-While):**
```plantuml
repeat
  :Action;
repeat while (Condition?) is (yes) not (no)
```
**While Loop:**
```plantuml
while (Condition?) is (true)
  :Action;
endwhile (false)
```

## Parallel Processing
```plantuml
fork
  :Action 1;
fork again
  :Action 2;
end fork
```

## Swimlanes (Partitioning)
Use pipes `|` to define columns/swimlanes.
```plantuml
|User|
start
:Login;
|System|
:Validate;
|User|
:Dashboard;
stop
```

## Grouping
```plantuml
group "Group Name"
  :Action;
end group

partition "Partition Name" {
  :Action;
}
```

## Notes
```plantuml
note right: This is a note
floating note left: Floating note
```

## Connectors (Goto)
```plantuml
(A)
detach
(A)
:Next Step;
```

## Colors
- Activity: `#Red:Error;`
- Connector: `#Geen:(A)`
