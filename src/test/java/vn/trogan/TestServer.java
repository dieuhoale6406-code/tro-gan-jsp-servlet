package vn.trogan;

import java.io.StringReader;
import java.nio.file.*;
import org.apache.catalina.startup.Tomcat;
import org.h2.tools.RunScript;
import vn.trogan.config.Database;

/** Isolated H2 database and actual Tomcat/Jasper; never touches the user's MySQL database. */
public final class TestServer implements AutoCloseable {
  private final Tomcat tomcat;
  public final String url;

  public TestServer(int port) throws Exception {
    System.setProperty(
        "DB_URL", "jdbc:h2:mem:trogan;MODE=MySQL;DATABASE_TO_LOWER=TRUE;DB_CLOSE_DELAY=-1");
    System.setProperty("DB_USER", "sa");
    System.setProperty("DB_PASSWORD", "");
    System.setProperty("DB_DRIVER", "org.h2.Driver");
    String sql =
        Files.readString(Path.of("database/tro_gan.sql"))
            .replaceAll("(?m)^CREATE DATABASE.*$", "")
            .replaceAll("(?m)^USE tro_gan;.*$", "");
    try (var c = Database.open()) {
      RunScript.execute(c, new StringReader(sql));
    }
    tomcat = new Tomcat();
    tomcat.setBaseDir(Files.createTempDirectory("trogan-tomcat-").toString());
    tomcat.setPort(port);
    tomcat.getConnector().setProperty("address", "127.0.0.1");
    var context =
        tomcat.addWebapp("/tro-gan", Path.of("src/main/webapp").toAbsolutePath().toString());
    context.setParentClassLoader(TestServer.class.getClassLoader());
    ((org.apache.tomcat.util.scan.StandardJarScanner) context.getJarScanner())
        .setScanClassPath(true);
    tomcat.start();
    url = "http://127.0.0.1:" + tomcat.getConnector().getLocalPort() + "/tro-gan";
  }

  public void close() throws Exception {
    tomcat.stop();
    tomcat.destroy();
  }

  public static void main(String[] args) throws Exception {
    try (TestServer server = new TestServer(args.length == 0 ? 8088 : Integer.parseInt(args[0]))) {
      System.out.println("PREVIEW_URL=" + server.url);
      Thread.currentThread().join();
    }
  }
}
