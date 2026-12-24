import org.jetbrains.kotlin.gradle.dsl.JvmTarget

plugins {
	kotlin("jvm") version "2.1.0"
	kotlin("plugin.serialization") version "2.1.0"
}

group = "com.blahmonster.prooflab"
version = "1.0.0"

repositories {
	mavenCentral()
}

dependencies {
	implementation("org.jetbrains.kotlinx:kotlinx-serialization-json:1.7.3")
	testImplementation(kotlin("test"))
}

// Target 17 bytecode on whatever JDK is installed; the Android app can't consume anything newer.
kotlin {
	compilerOptions { jvmTarget.set(JvmTarget.JVM_17) }
}

tasks.withType<JavaCompile>().configureEach { options.release.set(17) }

tasks.test {
	useJUnitPlatform()
	testLogging {
		events("passed", "failed", "skipped")
	}
}

/** Regenerates ../fixtures/conformance.json, the golden values the iOS tests assert against. */
tasks.register<JavaExec>("writeFixtures") {
	group = "verification"
	mainClass.set("com.blahmonster.prooflab.core.ConformanceKt")
	classpath = sourceSets["main"].runtimeClasspath
	args("../fixtures/conformance.json")
}
