FROM maven:3.9-eclipse-temurin-21 AS build
WORKDIR /src
COPY pom.xml ./
COPY src/ src/
RUN mvn -B -ntp package && test -s target/classes/HarborKt.class

FROM eclipse-temurin:21-jre
WORKDIR /srv
COPY --from=build /src/target/classes/ classes/
COPY --from=build /src/target/dependency/ lib/
USER 10001:10001
EXPOSE 8080
ENTRYPOINT ["java","-XX:ActiveProcessorCount=2","-XX:MaxRAMPercentage=50","-cp","classes:lib/*","HarborKt"]
