
import java.awt.*;
import java.awt.event.MouseEvent;
import java.io.BufferedReader;
import java.io.BufferedWriter;
import java.io.File;
import java.io.FileReader;
import java.io.FileWriter;
import java.io.InputStreamReader;
import java.util.ArrayList;
import javax.swing.*;
import javax.swing.event.MouseInputAdapter;

public class main extends JFrame {

  private int OrignalSizeX = 400;
  private int OrignalSizeY = 600;

  private int TranslateSizeX = 500;
  private int TranslateSizeY = 285;

  private int Gap = 10;

  private int TextSizeX = 450;
  private int TextSizeY = 20;

  private ArrayList<Component> list = new ArrayList<Component>();

  private ArrayList<JTextArea> TextLists = new ArrayList<JTextArea>();

  private void TextSetting() {
    JLabel OrignalText = new JLabel("원본 문자");
    JLabel GoogleText = new JLabel("구글 번역 결과:");
    JLabel PapaGoText = new JLabel("파파고 번역 결과:");

    OrignalText.setBounds(Gap, Gap, TextSizeX, TextSizeY);
    GoogleText.setBounds(OrignalSizeX + Gap * 3, Gap, TextSizeX, TextSizeY);
    PapaGoText.setBounds(OrignalSizeX + Gap * 3,
                         (Gap * 2) + TextSizeY + TranslateSizeY, TextSizeX,
                         TextSizeY);

    list.add(GoogleText);
    list.add(OrignalText);
    list.add(PapaGoText);
  }

  private void TextBoxSetting() {
    JTextArea Orignal = new JTextArea();
    JTextArea GoogleTrans = new JTextArea();
    JTextArea PapagoTrans = new JTextArea();

    Orignal.setCaretPosition(Orignal.getDocument().getLength());
    GoogleTrans.setCaretPosition(GoogleTrans.getDocument().getLength());
    PapagoTrans.setCaretPosition(PapagoTrans.getDocument().getLength());

    JScrollPane Orignal_Scroll = new JScrollPane(Orignal);
    JScrollPane GoogleTrans_Scroll = new JScrollPane(GoogleTrans);
    JScrollPane PapagoTrans_Scroll = new JScrollPane(PapagoTrans);

    Orignal_Scroll.setBounds(Gap, Gap + TextSizeY, OrignalSizeX, OrignalSizeY);
    GoogleTrans_Scroll.setBounds(OrignalSizeX + Gap * 3, Gap + TextSizeY,
                                 TranslateSizeX, TranslateSizeY);
    PapagoTrans_Scroll.setBounds(OrignalSizeX + Gap * 3,
                                 (Gap * 2) + (TextSizeY * 2) + TranslateSizeY,
                                 TranslateSizeX, TranslateSizeY);

    list.add(Orignal_Scroll);
    TextLists.add(Orignal);
    list.add(GoogleTrans_Scroll);
    TextLists.add(GoogleTrans);
    list.add(PapagoTrans_Scroll);
    TextLists.add(PapagoTrans);
  }

  private void ButtonSetting() {
    JButton Translate = new JButton("번역하기");
    Translate.setBounds(OrignalSizeX * 2 + Gap * 3, Gap * 4 + OrignalSizeY, 100,
                        30);
    Translate.addMouseListener(new MouseInputAdapter() {
      @Override
      public void mouseClicked(MouseEvent e) {
        super.mouseClicked(e);

        File file = new File("./Temp/text");
        try {
          BufferedWriter writer = new BufferedWriter(new FileWriter(file));
          writer.write(TextLists.get(0).getText());
          writer.close();

          String str;
          try {
            String[] cmd = {"/bin/sh", "-c", "python3 main.py"};
            ProcessBuilder processBuilder = new ProcessBuilder(cmd);
            Process process = processBuilder.start();

            BufferedReader reader = new BufferedReader(
                new InputStreamReader(process.getInputStream()));

            while ((str = reader.readLine()) != null) {
              System.out.println(str);
            }

            process.waitFor();
          } catch (Exception err) {
            err.printStackTrace();
          }

          File Readfile = new File("./Temp/text.out");
          BufferedReader Reading = new BufferedReader(new FileReader(Readfile));

          boolean isSecond = false;
          while ((str = Reading.readLine()) != null) {
            if (str.equals("-- [#~{END}~#] --")) {
              isSecond = true;
              continue;
            }

            if (isSecond)
              TextLists.get(1).setText(TextLists.get(1).getText() + str + '\n');
            else
              TextLists.get(2).setText(TextLists.get(2).getText() + str + '\n');
          }

          Reading.close();
        } catch (Exception err) {
          err.getStackTrace();
        }
      }
    });

    list.add(Translate);
  }

  public main(String title) {
    super(title);
    this.setSize(940, 710);
    this.setDefaultCloseOperation(JFrame.EXIT_ON_CLOSE);
    this.setLayout(null);

    TextSetting();
    TextBoxSetting();
    ButtonSetting();

    for (Component element : list) {
      this.add(element);
    }

    this.setVisible(true);
  }

  public static void main(String[] args) {
    main Main = new main("test");
    System.out.println(Main.getName());
  }
}