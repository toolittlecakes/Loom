public struct LoomShaderInstanceSpec { public static let floatsPerInstance = 20 }
public struct LoomShaderProgramError: Error, CustomStringConvertible { public let message: String; public init(_ m: String) { message = m }; public var description: String { message } }
