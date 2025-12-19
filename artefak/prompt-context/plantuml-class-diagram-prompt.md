# Context: PlantUML Class Diagram

Use this syntax guide to generate Class Diagrams.

## 1. Class Definitions
- **Class**: `class ClassName { ... }`
- **Abstract**: `abstract class Name`
- **Interface**: `interface IName`
- **Enum**: `enum EnumName { VAL1, VAL2 }`

## 2. Members & Visibility
- **Private**: `- field`
- **Protected**: `# field`
- **Public**: `+ method()`
- **Package**: `~ method()`
- **Static**: `{static} field`
- **Abstract**: `{abstract} method()`

```plantuml
class User {
  - id: int
  + get_name(): string
}
```

## 3. Relationships
- **Inheritance**: `Parent <|-- Child`
- **Implementation**: `Interface <|.. Class`
- **Composition**: `Whole *-- Part` (Strong)
- **Aggregation**: `Whole o-- Part` (Weak)
- **Association**: `A --> B` or `A -- B`
- **Dependency**: `A ..> B`

## 4. Multiplicity & Labels
- `User "1" --> "*" Order : places >`

## 5. Packages
Group related classes:
```plantuml
package "Models" {
  class User
  class Order
}
package "Controllers" {
  class AuthCtrl
}
```

## Example Template
```plantuml
@startuml
skinparam classAttributeIconSize 0

package "Backend" {
    class User {
        +id: int
        +username: string
    }
    class Post {
        +id: int
        +content: string
    }
}

User "1" *-- "*" Post : creates >
@enduml
```
