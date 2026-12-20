// swift-tools-version: 6.2
import PackageDescription

let package = Package(
    name: "PizzaCalculator",
    platforms: [.macOS(.v26)],
    products: [
        .executable(name: "PizzaCalculator", targets: ["PizzaCalculator"]),
    ],
    targets: [
        .target(name: "PizzaCore"),
        .executableTarget(name: "PizzaCalculator", dependencies: ["PizzaCore"]),
        .testTarget(
            name: "PizzaCoreTests",
            dependencies: ["PizzaCore"],
            resources: [.copy("fixtures.json")]
        ),
    ]
)
