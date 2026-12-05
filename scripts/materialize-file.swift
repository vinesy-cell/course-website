import Foundation

let path = CommandLine.arguments[1]
let url = URL(fileURLWithPath: path)
let coordinator = NSFileCoordinator()
var coordinationError: NSError?

coordinator.coordinate(readingItemAt: url, options: [], error: &coordinationError) { coordinatedURL in
    do {
        let data = try Data(contentsOf: coordinatedURL)
        print("bytes=\(data.count)")
    } catch {
        FileHandle.standardError.write(Data("read-error=\(error)\n".utf8))
        exit(2)
    }
}

if let coordinationError {
    FileHandle.standardError.write(Data("coord-error=\(coordinationError)\n".utf8))
    exit(1)
}
